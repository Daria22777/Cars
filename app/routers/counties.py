from app.models.countries import Countries
from sqlalchemy import select
from sqlalchemy.orm import Session


def get_all_countries(db: Session):
  return db.scalars(select(Countries).order_by(Countries.name)).all()