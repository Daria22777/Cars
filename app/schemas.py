from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ProductsIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    count: int = Field(ge=0, le=100)
    price: Decimal = Field(ge=Decimal("0.00"), le=Decimal("100000000.00"))
    country_id: int|None


class ProductsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    count: int
    price: Decimal
    country_id: int|None