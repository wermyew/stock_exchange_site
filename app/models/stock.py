from typing import Optional
from app.db import Base
from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy import String, ForeignKey
from app.models.users import Users


class Stock(Base):
    __tablename__ = "stocks"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(10))
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[float] = mapped_column(default=0.0)
    volume: Mapped[int] = mapped_column(default=0) # объем торгов

    updated_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey('users.id'))
    updated_by: Mapped[Optional[Users]] = relationship()