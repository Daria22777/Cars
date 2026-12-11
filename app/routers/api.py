from fastapi import APIRouter
from fastapi.params import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_role
from app.models.products import Products
from app.models.users import Users
from app.schemas import ProductsIn, ProductsOut

router = APIRouter()

@router.post("/api/products", response_model=ProductsOut, status_code=201)
def create_product(
    payload: ProductsIn,
    db: Session = Depends(get_db),
    user: Users = Depends(require_role("admin"))
):
    product = Products(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product