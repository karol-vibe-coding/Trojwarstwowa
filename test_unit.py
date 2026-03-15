from datetime import date
from unittest.mock import MagicMock

import pytest

from service import UserService


def make_service():
    repo = MagicMock()
    return UserService(repo), repo


def test_get_all_users_returns_list():
    service, repo = make_service()
    repo.get_all.return_value = [
        {"id": 1, "firstName": "Jan", "lastName": "Kowalski", "birthYear": 2000, "group": "user"}
    ]
    result = service.get_all_users()
    assert len(result) == 1
    assert result[0]["firstName"] == "Jan"
    assert "age" in result[0]
    assert "birthYear" not in result[0]


def test_get_all_users_empty():
    service, repo = make_service()
    repo.get_all.return_value = []
    assert service.get_all_users() == []


def test_get_user_found():
    service, repo = make_service()
    repo.get_by_id.return_value = {
        "id": 1, "firstName": "Anna", "lastName": "Nowak", "birthYear": 1990, "group": "admin"
    }
    user, error = service.get_user(1)
    assert error is None
    assert user["id"] == 1
    assert user["firstName"] == "Anna"


def test_get_user_not_found():
    service, repo = make_service()
    repo.get_by_id.return_value = None
    user, error = service.get_user(99)
    assert user is None
    assert error == "User not found"


def test_create_user_valid():
    service, repo = make_service()
    repo.add.return_value = {
        "id": 1, "firstName": "Jan", "lastName": "Kowalski", "birthYear": 2000, "group": "user"
    }
    user, error = service.create_user(
        {"firstName": "Jan", "lastName": "Kowalski", "birthYear": 2000, "group": "user"}
    )
    assert error is None
    assert user["id"] == 1


def test_create_user_missing_field():
    service, repo = make_service()
    _, error = service.create_user({"firstName": "Jan", "lastName": "Kowalski", "birthYear": 2000})
    assert error is not None
    assert "group" in error


def test_create_user_invalid_group():
    service, repo = make_service()
    _, error = service.create_user(
        {"firstName": "Jan", "lastName": "Kowalski", "birthYear": 2000, "group": "superadmin"}
    )
    assert error is not None


def test_create_user_invalid_birth_year():
    service, repo = make_service()
    _, error = service.create_user(
        {"firstName": "Jan", "lastName": "Kowalski", "birthYear": 1800, "group": "user"}
    )
    assert error is not None


def test_create_user_birth_year_in_future():
    service, repo = make_service()
    future_year = date.today().year + 1
    _, error = service.create_user(
        {"firstName": "Jan", "lastName": "Kowalski", "birthYear": future_year, "group": "user"}
    )
    assert error is not None


def test_create_user_empty_first_name():
    service, repo = make_service()
    _, error = service.create_user(
        {"firstName": "", "lastName": "Kowalski", "birthYear": 2000, "group": "user"}
    )
    assert error is not None


def test_update_user_valid():
    service, repo = make_service()
    repo.get_by_id.return_value = {
        "id": 1, "firstName": "Jan", "lastName": "Kowalski", "birthYear": 2000, "group": "user"
    }
    repo.update.return_value = {
        "id": 1, "firstName": "Piotr", "lastName": "Kowalski", "birthYear": 2000, "group": "user"
    }
    user, error = service.update_user(1, {"firstName": "Piotr"})
    assert error is None
    assert user["firstName"] == "Piotr"


def test_update_user_not_found():
    service, repo = make_service()
    repo.get_by_id.return_value = None
    user, error = service.update_user(99, {"firstName": "Piotr"})
    assert user is None
    assert error == "User not found"


def test_update_user_invalid_group():
    service, repo = make_service()
    repo.get_by_id.return_value = {
        "id": 1, "firstName": "Jan", "lastName": "Kowalski", "birthYear": 2000, "group": "user"
    }
    _, error = service.update_user(1, {"group": "vip"})
    assert error is not None


def test_update_user_unknown_field():
    service, repo = make_service()
    repo.get_by_id.return_value = {
        "id": 1, "firstName": "Jan", "lastName": "Kowalski", "birthYear": 2000, "group": "user"
    }
    _, error = service.update_user(1, {"email": "test@test.com"})
    assert error is not None


def test_delete_user_found():
    service, repo = make_service()
    repo.delete.return_value = {
        "id": 1, "firstName": "Jan", "lastName": "Kowalski", "birthYear": 2000, "group": "user"
    }
    success, error = service.delete_user(1)
    assert success is True
    assert error is None


def test_delete_user_not_found():
    service, repo = make_service()
    repo.delete.return_value = None
    success, error = service.delete_user(99)
    assert success is False
    assert error == "User not found"


def test_age_is_calculated_correctly():
    service, repo = make_service()
    current_year = date.today().year
    birth_year = current_year - 25
    repo.get_by_id.return_value = {
        "id": 1, "firstName": "Jan", "lastName": "Nowak", "birthYear": birth_year, "group": "user"
    }
    user, _ = service.get_user(1)
    assert user["age"] == 25
