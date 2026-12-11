from fastapi import APIRouter, Request, Depends, Form
from sqlalchemy.orm import Session
from starlette.responses import HTMLResponse, RedirectResponse

from app.avtorization import create_user
from app.database import get_db
from app.templates import templates

router = APIRouter()

@router.post("/registration", response_class=HTMLResponse)
def create_new_user(
    request: Request,
    db: Session = Depends(get_db),
    username: str = Form(...),
    password: str = Form(...),
):
    user = create_user(db, username, password)
    if not user:
        return templates.TemplateResponse(
            request=request,
            name="user_new.html",
            context={"error": True},
        )
    return templates.TemplateResponse(
        request=request,
        name="user_new.html",
        context={"success": True},
    )

@router.get("/registration", response_class=HTMLResponse)
def registration_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="user_new.html"
    )
