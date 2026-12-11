from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_role
from app.models.users import Users
from app.db_roles import get_all_users, update_user_role
from app.templates import templates

router = APIRouter()

@router.get("/users")
def users_page(
    request: Request,
    db: Session = Depends(get_db),
    current_user: Users = Depends(require_role("admin")),
):
    users = get_all_users(db)

    return templates.TemplateResponse(
        request=request,
        name="roles_edit.html",
        context={"users": users, "user": current_user},
    )

@router.post("/users/{user_id}/role")
def change_role(
    user_id: int,
    role: str = Form(...),
    db: Session = Depends(get_db),
    current_user: Users = Depends(require_role("admin")),
):

    if user_id != current_user.id:
        update_user_role(db, user_id, role)

    return RedirectResponse(url="/users", status_code=303)
