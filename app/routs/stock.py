from fastapi import APIRouter, Request, Form
from fastapi.params import Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db import get_db
from app.db_api import get_stock_by_id, get_stock_stats, update_stock_by_id
from app.dependencies import require_user, require_role
from app.models.stock import Stock
from app.models.users import Users
from app.templates import templates


router = APIRouter()


@router.get("/stocks/create", response_class=HTMLResponse)
def get_create_stock_page(
    request: Request,
    user: Users = Depends(require_role("trader")),
):
    return templates.TemplateResponse(
        request=request,
        name="stocks_new.html",
    )


@router.get('/')
def root():

    return RedirectResponse(url='/stocks')


@router.get("/stock/{id}", response_class=HTMLResponse)
def stock_info(
    id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
):
    stock = get_stock_by_id(db, id)

    return templates.TemplateResponse(
        request=request,
        name="stock_info.html",
        context={
            "stock": stock,
            "user": user,
        },
    )


@router.get("/stock/{id}/edit", response_class=HTMLResponse)
def stock_edit_page(
    id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_role("trader")),
):
    stock = get_stock_by_id(db, id)

    return templates.TemplateResponse(
        request=request,
        name="stock_edit.html",
        context={
            "stock": stock,
            "user": user,
        },
    )


@router.post("/stock/{id}/edit", response_class=HTMLResponse)
def stock_edit(
    id: int,
    request: Request,
    db: Session = Depends(get_db),
    price: float = Form(),
    volume: int = Form(),
    user: Users = Depends(require_role("trader")),
):
    stock_data = {
        "price": price,
        "volume": volume,
    }

    update_stock_by_id(db, id, stock_data)

    return RedirectResponse(
        "/stock/{id}/edit".format(id=id),
        status_code=302,
    )


@router.get("/stocks")
def stocks_info(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
):
    stocks = db.scalars(select(Stock).order_by(Stock.id)).all()

    return templates.TemplateResponse(
        request=request,
        name="stocks.html",
        context={
            "stocks": stocks,
            "user": user,
        },
    )


@router.get("/stats", response_class=HTMLResponse)
def stats_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
):
    stats = get_stock_stats(db)

    return templates.TemplateResponse(
        request=request,
        name="stats.html",
        context={
            "stats": stats,
            "user": user,
        },
    )


@router.post("/stocks/{id}/delete")
def delete_stock(
    id: int,
    db: Session = Depends(get_db),
    user: Users = Depends(require_role("admin")),
):
    stock = get_stock_by_id(db, id)
    if stock:
        db.delete(stock)
        db.commit()

    return RedirectResponse("/stocks", status_code=302)