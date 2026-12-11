from sqlalchemy import select
from sqlalchemy.orm import Session

from app import auth
from app.models.users import Users

def create_user(db: Session, username: str, password: str):
  user = db.scalar(select(Users).where(Users.username == username))

  if user:
    return None

  hash_password = auth.hash_password(password)
  user = Users(username=username, password=hash_password, role="user")
  db.add(user)
  db.commit()
  db.refresh(user)
  return user