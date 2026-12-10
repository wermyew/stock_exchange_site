from fastapi import APIRouter
from fastapi.params import Depends
from sqlalchemy.orm import Session
from app.models.stock import Stock
from app.db import get_db
from app.dependencies import require_role
from app.models.users import Users
from app.schemas import StockIn, StocksOut

router = APIRouter()

#                              отсекаем лишние поля валидацией,201 - создано
@router.post("/api/stocks", response_model=StocksOut, status_code=201)
def create_stock(
    payload: StockIn, # валидируем JSON из тела запроса
    db: Session = Depends(get_db),
    user: Users = Depends(require_role("trader")),
):
    stock = Stock(**payload.model_dump()) # превращаем pydantic-объект в словарь и распаковываем
    db.add(stock)
    db.commit()

    return stock # сохраняем, прогоняя через StocksOut