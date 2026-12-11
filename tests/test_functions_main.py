from app.models.products import Products


def test_create_product_as_admin(admin_client, product_payload):
    response = admin_client.post("/api/products", json=product_payload)
    assert response.status_code in (200, 201)
    data = response.json()
    assert data["name"] == "BMW X6 M"
    assert data["count"] == 7


def test_create_product_forbidden_for_user(user_client, product_payload):
    response = user_client.post("/api/products", json=product_payload)
    assert response.status_code == 403


def test_create_product_validation_error(admin_client):
    bad_payload = {"name": "", "count": 999, "price": -50, "country_id": None}
    response = admin_client.post("/api/products", json=bad_payload)
    assert response.status_code == 422


def test_get_products_page(admin_client, db_session):
    db_session.add(Products(name="BMW M3", count=2, price=7500000))
    db_session.commit()

    response = admin_client.get("/products")
    assert response.status_code == 200
    assert "BMW M3" in response.text


def test_delete_product(admin_client, db_session):
    car = Products(name="BMW X1", count=3, price=3500000)
    db_session.add(car)
    db_session.commit()

    response = admin_client.post(f"/products/{car.id}/delete", follow_redirects=False)
    assert response.status_code in (302, 303)
    assert db_session.get(Products, car.id) is None
