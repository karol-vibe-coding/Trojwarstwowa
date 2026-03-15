import json

import pytest

from app import app, repository


@pytest.fixture(autouse=True)
def clear_repository():
    repository._users.clear()
    repository._next_id = 1


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


VALID_USER = {
    "firstName": "Jan",
    "lastName": "Kowalski",
    "birthYear": 1995,
    "group": "user",
}


def post_user(client, data=None):
    if data is None:
        data = VALID_USER
    return client.post("/users", data=json.dumps(data), content_type="application/json")


def test_get_users_empty(client):
    response = client.get("/users")
    assert response.status_code == 200
    assert response.get_json() == []


def test_get_users_returns_created(client):
    post_user(client)
    response = client.get("/users")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    assert data[0]["firstName"] == "Jan"


def test_get_user_by_id(client):
    post_user(client)
    response = client.get("/users/1")
    assert response.status_code == 200
    assert response.get_json()["id"] == 1


def test_get_user_not_found(client):
    response = client.get("/users/999")
    assert response.status_code == 404


def test_create_user_success(client):
    response = post_user(client)
    assert response.status_code == 201
    data = response.get_json()
    assert data["id"] == 1
    assert data["firstName"] == "Jan"
    assert "age" in data
    assert "birthYear" not in data


def test_create_user_missing_field(client):
    response = post_user(client, {"firstName": "Jan", "lastName": "Nowak", "birthYear": 1990})
    assert response.status_code == 400


def test_create_user_invalid_group(client):
    user = {**VALID_USER, "group": "vip"}
    response = post_user(client, user)
    assert response.status_code == 400


def test_create_user_invalid_birth_year(client):
    user = {**VALID_USER, "birthYear": 1800}
    response = post_user(client, user)
    assert response.status_code == 400


def test_create_user_no_json(client):
    response = client.post("/users", data="not json", content_type="text/plain")
    assert response.status_code in (400, 415)


def test_update_user_success(client):
    post_user(client)
    response = client.patch(
        "/users/1",
        data=json.dumps({"firstName": "Piotr"}),
        content_type="application/json",
    )
    assert response.status_code == 200
    assert response.get_json()["firstName"] == "Piotr"


def test_update_user_not_found(client):
    response = client.patch(
        "/users/999",
        data=json.dumps({"firstName": "Piotr"}),
        content_type="application/json",
    )
    assert response.status_code == 404


def test_update_user_invalid_group(client):
    post_user(client)
    response = client.patch(
        "/users/1",
        data=json.dumps({"group": "superuser"}),
        content_type="application/json",
    )
    assert response.status_code == 400


def test_update_user_unknown_field(client):
    post_user(client)
    response = client.patch(
        "/users/1",
        data=json.dumps({"email": "x@x.com"}),
        content_type="application/json",
    )
    assert response.status_code == 400


def test_delete_user_success(client):
    post_user(client)
    response = client.delete("/users/1")
    assert response.status_code == 204
    assert client.get("/users/1").status_code == 404


def test_delete_user_not_found(client):
    response = client.delete("/users/999")
    assert response.status_code == 404


def test_response_has_age_not_birth_year(client):
    post_user(client)
    data = client.get("/users/1").get_json()
    assert "age" in data
    assert "birthYear" not in data
