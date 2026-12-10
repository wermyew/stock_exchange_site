from pydantic import BaseModel, ConfigDict, Field, field_validator


# схема для входящих данных
class StockIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True) # pydantic уберёт пробелы

    ticker: str = Field(min_length=1, max_length=10)
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(ge=0)
    volume: int = Field(ge=0)

    @field_validator('ticker', 'name')
    @classmethod
    def to_upper(cls, value: str) -> str:

        return value.upper()


# схема для исходящих данных
class StocksOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticker: str
    name: str
    price: float
    volume: int