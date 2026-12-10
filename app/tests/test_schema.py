import pytest
from pydantic import ValidationError
from app.schemas import StockIn


# pydantic убирает пробелы
def test_stock_create_stripes_whitespace(stock_payload):
    stock_payload["name"] = "    Сбербанк    "

    stock = StockIn(**stock_payload)

    assert stock.name == "СБЕРБАНК"
    assert stock.ticker == "TEST"


@pytest.mark.parametrize(
    "field, value",
    [
        ("price", -1),
        ("volume", -10),
        ("ticker", ""),
        ("ticker", "TOOOLOOOONGTICKER"),
    ]
)
def test_stock_create_rejects_invalid_data(field, value, stock_payload):
    stock_payload[field] = value

    with pytest.raises(ValidationError) as exc_info: # ожидаем ошибку от pydantic
        StockIn(**stock_payload)

    # проверяем, что ошибка возникла именно в том поле, которое мы сломали
    assert exc_info.value.errors()[0]["loc"] == (field,)