from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.users import Users

def get_all_users(db: Session):
    return db.scalars(select(Users).order_by(Users.id)).all()

def update_user_role(db: Session, user_id: int, new_role: str):
    user = db.scalar(select(Users).where(Users.id == user_id))
    if user and new_role in ("user", "moderator", "admin"):
        user.role = new_role
        db.commit()
