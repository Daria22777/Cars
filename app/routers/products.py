from fastapi import Request, APIRouter
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.params import Form, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.db_api import get_product_by_id, get_product_stats, update_product_by_id
from app.models.products import Products
from app.routers.counties import get_all_countries
from app.templates import templates
from app.models.users import Users
from app.dependencies import require_role, require_user

router = APIRouter()

@router.get("/products/new", response_class=HTMLResponse)
def product_new_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_role("moderator")),
):
    countries = get_all_countries(db)
    return templates.TemplateResponse(
        request=request,
        name="product_new.html",
        context={"user": user, "countries": countries}
    )

@router.get("/products/{product_id}", response_class=HTMLResponse)
def product_info(
        product_id:int,
        request: Request,
        db: Session = Depends(get_db),
        user:  Users = Depends(require_user),
):

    product = get_product_by_id(db,product_id)
    return templates.TemplateResponse(
        request=request,
        name="product.html",
        context={"product": product,
                 "user": user}
    )

@router.get("/products/{product_id}/edit", response_class=HTMLResponse)
def product_edit_page(
        product_id: int,
        request: Request,
        db: Session = Depends(get_db),
        user: Users = Depends(require_role("moderator")),
):

    product = get_product_by_id(db,product_id)
    countries = get_all_countries(db)
    return templates.TemplateResponse(
        request=request,
        name="product_edit.html",
        context={"product": product, "countries": countries, "user": user},
    )

@router.post("/products/{product_id}/edit", response_class=HTMLResponse)
def product_edit(
        product_id: int,
        request: Request,
        user: Users = Depends(require_role("moderator")),
        db: Session = Depends(get_db),
        name: str = Form(...),
        count: int = Form(...),
        price: int = Form(...),
        country_id: str = Form(""),
):
    country_id = int(country_id) if country_id.isdigit() else None

    product_data = {
        "name": name,
        "count": count,
        "price": price,
        "country_id": country_id,
        "update_by_id": user.id,
    }
    update_product_by_id(db,product_id,product_data)

    return RedirectResponse(f"/products/{product_id}/edit", status_code=302)

@router.get("/products", response_class=HTMLResponse)
def products_info(
        request: Request,
        db: Session = Depends(get_db),
        user: Users = Depends(require_user),
):

    try:
        products = db.query(Products).order_by(Products.id).all()
        return templates.TemplateResponse(
            request=request,
            name="products.html",
            context={"products": products, "user": user}
        )
    finally:
        db.close()

@router.get("/stats", response_class=HTMLResponse)
def stat_page(request: Request, db: Session = Depends(get_db),user:  Users = Depends(require_user),):

    stats =  get_product_stats(db)
    return templates.TemplateResponse(
        request=request,
        name="stat.html",
        context={"stats": stats,
                 "user": user}
    )

@router.post("/products/{product_id}/delete", response_class=RedirectResponse)
def product_delete(
    product_id: int,
    db: Session = Depends(get_db),
    user: Users = Depends(require_role("moderator")),
):
    product = get_product_by_id(db, product_id)
    if product:
        db.delete(product)
        db.commit()
    return RedirectResponse("/products", status_code=302)