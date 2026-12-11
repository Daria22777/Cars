from sqlalchemy import func,select
from sqlalchemy.orm import Session

from app.db import products
from app.models.products import Products

def get_product_by_id(db:Session, id: int):
    return db.scalar(select(Products).where(Products.id == id))

def get_product_stats(db: Session):
    stats = []
    for subject, column in (
        ("Price", Products.price),

    ):
        row = db.execute(
            select(func.avg(column), func.max(column), func.min(column))
        ).one()

        stats.append({
            "name": subject,
            "avg": row[0] or 0.0,
            "max": row[1] or 0,
            "min": row[2] or 0,
        })

    return stats

def update_product_by_id(db: Session, product_id: int, product_data: dict):
    product = get_product_by_id(db, product_id)
    for key,value in product_data.items():
        setattr(product, key, value)
    db.commit()