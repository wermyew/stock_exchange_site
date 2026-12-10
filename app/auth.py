import secrets
import hashlib
from fastapi import Response, Request, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db import get_db
from app.models.sessions import Sessions
from app.models.users import Users


def hash_password(password: str):

    return hashlib.sha256(password.encode()).hexdigest()


def check_credentials(db: Session, username: str, password: str) -> Users | None:
    user = db.scalar(select(Users).where(Users.username == username).select_from(Users))
    if user is None:

        return None

    if user.password != hash_password(password):

        return None

    return user


# после успешного ввода пароля
def login_user(db: Session, response: Response, user: Users):
    session_id = secrets.token_hex(16)
    db.add(Sessions(session_id=session_id, user_id=user.id))
    response.set_cookie("session_id", session_id) # кладём токен в браузер
    db.commit()

    return session_id


def get_current_user(
        request: Request,
        db: Session = Depends(get_db)
):
    session_id = request.cookies.get("session_id") # есть ли браузере кука
    if not session_id:

        return None

    session = db.scalar(select(Sessions).where(Sessions.session_id == session_id))

    if not session:

        return None

    return session.user


def logout_user(db: Session, response: Response, request: Request):
    session_id = request.cookies.get("session_id")
    if session_id is not None:
        session = db.scalar(select(Sessions).where(Sessions.session_id == session_id))
        db.delete(session)
        db.commit()
    response.delete_cookie("session_id")


def create_user(db: Session, username: str, password: str, role: str = "user"):
    existing = db.scalar(select(Users).where(Users.username == username))
    if existing:

        return None

    new_user = Users(
        username=username,
        password=hash_password(password),
        role=role,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user) # объект обновляется данными из бд, например, у него появляется id

    return new_user