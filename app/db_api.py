from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models.stock import Stock


def get_stock_by_id(db: Session, id: int):

    return db.scalar(select(Stock).where(Stock.id == id))


def get_stock_stats(db: Session):
    stats = []
    for item, column in (
            ("price", Stock.price),
            ("volume", Stock.volume),
    ):
        row = db.execute(select(func.avg(column), func.sum(column))).one()
        stats.append({
            "name": item,
            "avg": round(row[0], 2) if row[0] else 0,
            "sum": row[1] or 0,
        })

    return stats


def update_stock_by_id(db: Session, id: int, data: dict):
    stock = get_stock_by_id(db, id)
    for key, value in data.items(): # передали {"price": 100.0, "volume": 50}
        setattr(stock, key, value)
    db.commit()

    return stock
