import csv
from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.products import Products
from app.models.etl_run import EtlRun
from app.database import BASE_DIR

DATA_DIR = BASE_DIR / "app" / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
SAMPLE_CSV = DATA_DIR / "sample" /"price_upload.csv"

def extract_csv(path: Path):
    with path.open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

def parse_count(v):
    s = str(v).strip() if v else ""
    if not s.isdigit():
        return None
    if 0 <= int(s) <= 100:
        return int(s)
    return None

def parse_price(v):
    s = str(v).strip() if v else ""
    if not s.isdigit():
        return None
    if 0 <= float(s) <= 100_000_000:
        return float(s)
    return None

def transform_dataframe(raw:pd.DataFrame):
    df = raw.copy()

    df["name"] = df["name"].astype(str).str.strip().str.upper()
    df["count"] = pd.Series([parse_count(v) for v in df["count"]])
    df["price"] =  pd.Series([parse_price(v) for v in df["price"]])

    valid = df["name"].ne("")
    for col in ["count", "price"]:
        valid &= df[col].notna()
    rejected = df[~valid]
    ok = df[valid]

    clean = ok.groupby("name")[["count", "price"]].max().reset_index()
    return clean,rejected

def load_products(db: Session, products: pd.DataFrame, user_id: int):
    existing = {n.strip().upper() for n in db.scalars(select(Products.name))}
    new = products[~products["name"].isin(existing)]

    db.add_all(
        [
            Products(
                name=row.name,
                count=int(row.count),
                price=float(row.price),
            )
            for row in new.itertuples()
        ]
    )
    db.commit()
    return len(new)


def create_run(db: Session, mode: str, filename: str, user_id: int | None):
    run = EtlRun(
        mode=mode,
        source_filename=filename,
        started_by_id=user_id,
    )
    db.add(run)
    db.commit()
    return run

def fail_run(db:Session, run:EtlRun, error:str):
    run.error = str(error)
    run.status = "failed"
    run.finished_at = datetime.now()
    db.commit()

def finish_run(
        db:Session,
        run:EtlRun,
        extracted:pd.DataFrame,
        rejected:pd.DataFrame
):
    run.finished_at = datetime.now()
    run.status = "finished"
    run.rows_extracted = extracted
    run.rows_rejected =rejected
    db.commit()


def run_etl(db: Session, path: Path, user_id: int):
    run = create_run(db, "etl", path.name, user_id)
    try:
        rows = extract_csv(path)
        clean, rejected = transform_dataframe(
            pd.DataFrame(
                rows,
                columns=["id", "name", "count", "price"]
            )
        )
        load_products(db, clean, user_id)
        finish_run(db, run, len(rows), len(rejected))
    except Exception as e:
        fail_run(db, run, e)
    return run

    id: Mapped[int] = mapped_column(primary_key = True)
    mode: Mapped[str] = mapped_column(String(10))
    source_filename: Mapped[str] = mapped_column(String(200))
    started_at:Mapped[datetime] = mapped_column(default = datetime.now)
    finished_at: Mapped[Optional[datetime]] = mapped_column(default = None)
    status: Mapped[str] = mapped_column(default = "running")
    rows_extracted: Mapped[int] = mapped_column(default = 0)
    rows_rejected: Mapped[int] = mapped_column(default = 0)

    error: Mapped[Optional[str]] = mapped_column(Text,default = None)
    started_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    started_by: Mapped[Optional[Users]] = relationship()

def list_sources():
    sources = ["sample"]
    if UPLOAD_DIR.exists():
        sources += sorted(p.name for p in UPLOAD_DIR.iterdir() if p.is_file())
    return sources

def resolve_source(name: str):
    if name:
        candidate = UPLOAD_DIR / Path(name).name
        if candidate.exists():
            return candidate
    return SAMPLE_CSV