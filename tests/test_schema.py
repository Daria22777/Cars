from decimal import Decimal
import pytest
from pydantic import ValidationError

from app.schemas import ProductsIn


def test_products_create_strips_name(product_payload):
    product_payload["name"] = "   BMW 3 Series    "

    product = ProductsIn(**product_payload)

    assert product.name == "BMW 3 Series"
    assert product.price == Decimal(str(product_payload["price"]))


@pytest.mark.parametrize(
    "field, value",
    [
        ("count", -1),
        ("count", 101),
        ("count", 1000000),
        ("price", -1),
        ("price", 1000000000),
    ]
)
def test_products_create_rejects_invalid_values(field, value, product_payload):
    product_payload[field] = value

    with pytest.raises(ValidationError) as exc_info:
        ProductsIn(**product_payload)

    assert exc_info.value.errors()[0]["loc"] == (field,)
