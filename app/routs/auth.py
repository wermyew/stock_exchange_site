from fastapi import Request, Form, APIRouter, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from app.auth import check_credentials, login_user, logout_user, create_user
from app.db import get_db
from app.templates import templates
from sqlalchemy.orm import Session


router = APIRouter()


# страница входа
@router.get("/login", response_class=HTMLResponse)
def somebody_login(request: Request, error: str | None = None, msg: str | None = None):

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={
            "error": error,
            "msg": msg
        },
    )


# обработка отправки формы входа
@router.post("/api/login")
def login(
        request: Request,
        db: Session = Depends(get_db),
        username: str = Form(),
        password: str = Form(),
):
    user = check_credentials(db, username, password)
    if user is None:

        return RedirectResponse("/login?error=wrong", status_code=302)

    response = RedirectResponse("/stocks", status_code=302)
    login_user(db, response, user) # создаем сессию, сохраняем в бд, вешаем куку на response

    return response


@router.post("/api/logout", response_class=RedirectResponse)
def logout(
        request: Request,
        db: Session = Depends(get_db),
):
    response = RedirectResponse("/login", status_code=302)
    logout_user(db, response, request)

    return response


@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request, error: str | None = None):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={"error": error},
    )


@router.post("/api/register")
def register_user(
    request: Request,
    db: Session = Depends(get_db),
    username: str = Form(),
    password: str = Form(),
):
    user = create_user(db, username, password)

    if user is None:

        return RedirectResponse("/register?error=exists", status_code=302)

    return RedirectResponse("/login?msg=registered", status_code=302)