import hashlib

from app.database import Base, engine, SessionLocal
from app.models.products import Products
from app.models.users import Users
from app.models.countries import Countries

from sqlalchemy import select,func

DEFAULT_COUNTRIES = [
    "Германия",
    "Япония",
    "США",
    "Россия",
    "Южная Корея",
]

DEFAULT_PRODUCTS = [
    ("BMW 3 Series", 4, 4800000, "Германия"),
    ("BMW 5 Series", 3, 6900000, "США"),
    ("BMW M5", 2, 11500000, "Германия"),
    ("BMW X5", 5, 9200000, "США"),
    ("BMW X6", 2, 10400000, "Германия"),
]

USERS = [
    ("admin", hashlib.sha256("12345".encode()).hexdigest(), "admin"),
    ("moderator", hashlib.sha256("qwerty".encode()).hexdigest(), "moderator"),
    ("user", hashlib.sha256("asdfg".encode()).hexdigest(), "user"),
]


def init_db():
    Base.metadata.create_all(engine)

    with SessionLocal() as db:
        if db.scalar(select(func.count()).select_from(Countries)) == 0:
            for name in DEFAULT_COUNTRIES:
                db.add(Countries(name=name))
            db.flush()
        if db.scalar(select(func.count()).select_from(Products)) == 0:
            countries = {c.name: c.id for c in db.scalars(select(Countries)).all()}
            for name, count, price, country_name in DEFAULT_PRODUCTS:
                db.add(Products(
                    name=name,count=count,price=price,country_id=countries.get(country_name)
                ))
        if db.scalar(select(func.count()).select_from(Users)) == 0:
            for username,password,role in USERS:
                db.add(Users(username=username,password=password,role=role))

        db.commit()