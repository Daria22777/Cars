from decimal import Decimal

from app.models.products import Products


def test_list_products_requiers_login(client):
    response = client.get("/products", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"] == "/login"

def test_create_product_saves_data(admin_client, db_session, product_payload):
    response = admin_client.post("/api/products", json=product_payload)

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == product_payload["name"]
    assert body["count"] == product_payload["count"]
    assert Decimal(body["price"]) == Decimal(product_payload["price"])

    saved_product = db_session.get(Products, body["id"])
    assert saved_product is not None
    assert saved_product.name == product_payload["name"]
