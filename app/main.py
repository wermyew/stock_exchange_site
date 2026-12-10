from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.seed import init_db
from app.routs.auth import router as auth_router
from app.routs.stock import router as stock_router
from app.routs.etl import router as etl_router
from app.routs.api import router as api_router
from app.templates import templates


app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

init_db()

app.include_router(auth_router)
app.include_router(stock_router)
app.include_router(etl_router)
app.include_router(api_router)


# глобальный обработчик ошибки 401, редирект на страницу /login
@app.exception_handler(401)
def not_logged_in(request: Request, exc: HTTPException):
    response = RedirectResponse("/login", status_code=302)
    response.delete_cookie("session_id")

    return response


# глобальный обработчик ошибки 403, отправляем на страницу с ошибкой "Недостаточно прав"
@app.exception_handler(403)
def forbidden(request: Request, exc: HTTPException):
    return templates.TemplateResponse(
        request=request,
        name="403.html",
        status_code=403,
    )