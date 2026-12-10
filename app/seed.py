import hashlib
from app.db import Base, engine, SessionLocal
from sqlalchemy import select, func
from app.models.stock import Stock
from app.models.users import Users


STOCKS = [
    ('SBER', 'Сбербанк', 300.93, 1000000),
    ('GAZP', 'Газпром', 115.67, 550000),
    ('YNDX', 'Яндекс', 4695.8, 1000000),
    ('TATN', 'Татнефть', 658.0, 1000000),
]

USERS = [
    ("vasya", hashlib.sha256("6767".encode()).hexdigest(), "admin"),
    ("dobrik", hashlib.sha256("qwerty".encode()).hexdigest(), "trader"),
    ("tolyan", hashlib.sha256("228228".encode()).hexdigest(), "user"),
]


def init_db():
    Base.metadata.create_all(bind=engine) # смотрит на все классы, которые наследовались от Base, и создаёт их все

    with SessionLocal() as db:
        if db.scalar(select(func.count()).select_from(Stock)) == 0: # чтобы не добавлялись дубликаты при каждом запуске
            for ticker, name, price, volume in STOCKS:
                db.add(Stock(ticker=ticker, name=name, price=price, volume=volume))

        if db.scalar(select(func.count()).select_from(Users)) == 0:
            for username, password, role in USERS:
                db.add(Users(username=username, password=password, role=role))

        db.commit() # добавляет из памяти в реальную бд