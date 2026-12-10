from app.models.stock import Stock


# проверяем, что без логина не пускает в список акций
def test_list_stocks_requires_login(client):
    # запрещаем автоматически переходить по редиректу (нужен факт редиректа)
    response = client.get("/stocks", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"] == '/login' # проверяем, что редирект ведет на /login


# проверяем, что трейдер может создать акцию
def test_create_stock_saves_data(trader_client, db_session, stock_payload):
    response = trader_client.post("/api/stocks", json=stock_payload)

    assert response.status_code == 201
    body = response.json()
    assert body["ticker"] == "TEST"

    saved_stock = db_session.get(Stock, body["id"]) # берем id из ответа и ищем акцию в тестовой базе
    assert saved_stock is not None # проверка сохранения
    assert saved_stock.name == "ТЕСТ"


# проверка, что трейдер может удалять
def test_delete_stock_forbidden_for_trader(trader_client):
    response = trader_client.post("/stocks/999/delete", follow_redirects=False)

    assert response.status_code in [200, 403]
    if response.status_code == 200:
        assert "Недостаточно прав" in response.text # проверяем, что в тексте ответа есть "Недостаточно прав"