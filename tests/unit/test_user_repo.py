# tests/test_user_repo.py
from decimal import Decimal

import pytest
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from db.models import User, Book
from db.users_repo import UserRepo
from utils.config_store import StoreConfig



def _fake_config(
    store_open=True,
    max_books_per_user=5,
    hide_expensive_books=False,
    expensive_price_threshold=500.0,
    hide_out_of_stock=False,
):
    return StoreConfig(
        store_open=store_open,
        max_books_per_user=max_books_per_user,
        hide_expensive_books=hide_expensive_books,
        expensive_price_threshold=expensive_price_threshold,
        hide_out_of_stock=hide_out_of_stock,
    )




def test_create_user_success(session):

    repo = UserRepo(session)
    user = User(
        first_name="Ivan",
        last_name="Tester",
        email="ivan@test.com",
        hashed_password="hashed",
        balance=Decimal("150.00"),
    )


    created = repo.create_user(user)


    assert created.id is not None
    assert created.email == "ivan@test.com"
    assert created.balance == Decimal("150.00")


def test_create_user_duplicate_email(session):

    repo = UserRepo(session)

    user1 = User(
        first_name="Ivan",
        last_name="One",
        email="dup@test.com",
        hashed_password="hashed",
        balance=Decimal("10.00"),
    )
    user2 = User(
        first_name="Ivan",
        last_name="Two",
        email="dup@test.com",  # той самий email
        hashed_password="hashed",
        balance=Decimal("20.00"),
    )

    session.add(user1)
    session.commit()


    with pytest.raises(IntegrityError):
        repo.create_user(user2)



def test_get_user_by_id_success(session):
    repo = UserRepo(session)
    user = User(
        first_name="Ivan",
        last_name="Found",
        email="found@test.com",
        hashed_password="hashed",
        balance=Decimal("100.00"),
    )
    session.add(user)
    session.commit()
    session.refresh(user)


    result = repo.get_user_by_id(user.id)

    # Assert
    assert result.id == user.id
    assert result.email == "found@test.com"


def test_get_user_by_id_not_found(session):
    # Arrange
    repo = UserRepo(session)

    # Act / Assert
    with pytest.raises(HTTPException) as exc_info:
        repo.get_user_by_id(9999)

    assert exc_info.value.status_code == 404
    assert "User not found" in exc_info.value.detail




def test_update_user_success(session):
    repo = UserRepo(session)
    user = User(
        first_name="Ivan",
        last_name="Old",
        email="old@test.com",
        hashed_password="hashed",
        balance=Decimal("50.00"),
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    user.email = "new@test.com"
    user.first_name = "NewName"

    updated = repo.update_user(user)

    assert updated.email == "new@test.com"
    assert updated.first_name == "NewName"

    fresh = repo.get_user_by_id(user.id)
    assert fresh.email == "new@test.com"
    assert fresh.first_name == "NewName"


def test_update_user_duplicate_email(session):

    repo = UserRepo(session)

    user1 = User(
        first_name="Ivan",
        last_name="One",
        email="one@test.com",
        hashed_password="hashed",
        balance=Decimal("10.00"),
    )
    user2 = User(
        first_name="Ivan",
        last_name="Two",
        email="two@test.com",
        hashed_password="hashed",
        balance=Decimal("20.00"),
    )

    session.add_all([user1, user2])
    session.commit()
    session.refresh(user1)
    session.refresh(user2)

    # намагаємось оновити user2 на email, який уже зайнятий user1
    user2.email = "one@test.com"


    with pytest.raises(IntegrityError):
        repo.update_user(user2)



def test_delete_user_success(session):

    repo = UserRepo(session)

    user = User(
        first_name="User",
        last_name="ToDelete",
        email="delete@test.com",
        hashed_password="hashed",
        balance=Decimal("0.00"),
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    user_id = user.id


    repo.delete_by_id(user_id)

    with pytest.raises(HTTPException) as exc_info:
        repo.get_user_by_id(user_id)

    assert exc_info.value.status_code == 404
    assert "User not found" in exc_info.value.detail


def test_delete_user_not_found(session):
    repo = UserRepo(session)
    with pytest.raises(HTTPException) as exc_info:
        repo.delete_by_id(9999)

    assert exc_info.value.status_code == 404
    assert "User not found" in exc_info.value.detail



def test_buy_book_success(session, monkeypatch):
    monkeypatch.setattr(
        "db.users_repo.load_config",
        lambda: _fake_config(store_open=True, max_books_per_user=5),
    )

    user = User(
        first_name="Ivan",
        last_name="Test",
        email="ivan@example.com",
        hashed_password="hashed",
        balance=Decimal("100.00"),
    )
    book = Book(
        title="Test Book",
        description=None,
        year_published=2024,
        price=50.0,
        stock=10,
    )

    session.add_all([user, book])
    session.commit()
    session.refresh(user)
    session.refresh(book)

    repo = UserRepo(session)

    # Act
    updated_user = repo.buy_book(user_id=user.id, book=book)

    # Assert
    assert len(updated_user.purchased_books) == 1
    assert updated_user.purchased_books[0].id == book.id
    assert updated_user.balance == Decimal("50.0")
    assert book.stock == 9


def test_buy_book_store_closed(session, monkeypatch):
    monkeypatch.setattr(
        "db.users_repo.load_config",
        lambda: _fake_config(store_open=False),
    )

    user = User(
        first_name="Ivan",
        last_name="Test",
        email="ivan@example.com",
        hashed_password="hashed",
        balance=Decimal("100.00"),
    )
    book = Book(
        title="Test Book",
        description=None,
        year_published=2024,
        price=50.0,
        stock=10,
    )

    session.add_all([user, book])
    session.commit()
    session.refresh(user)
    session.refresh(book)

    repo = UserRepo(session)

    with pytest.raises(HTTPException) as exc_info:
        repo.buy_book(user_id=user.id, book=book)

    assert exc_info.value.status_code == 503
    assert "Магазин тимчасово зачинений" in exc_info.value.detail


def test_buy_book_reach_max_books_per_user(session, monkeypatch):
    monkeypatch.setattr(
        "db.users_repo.load_config",
        lambda: _fake_config(store_open=True, max_books_per_user=1),
    )

    user = User(
        first_name="Ivan",
        last_name="Test",
        email="ivan@example.com",
        hashed_password="hashed",
        balance=Decimal("200.00"),
    )

    first_book = Book(
        title="Book 1",
        description=None,
        year_published=2024,
        price=50.0,
        stock=10,
    )

    second_book = Book(
        title="Book 2",
        description=None,
        year_published=2024,
        price=50.0,
        stock=10,
    )

    session.add_all([user, first_book, second_book])
    session.commit()
    session.refresh(user)
    session.refresh(first_book)
    session.refresh(second_book)

    repo = UserRepo(session)

    # перша покупка — ок
    repo.buy_book(user_id=user.id, book=first_book)

    # Act / Assert: друга має впертись у ліміт
    with pytest.raises(HTTPException) as exc_info:
        repo.buy_book(user_id=user.id, book=second_book)

    assert exc_info.value.status_code == 400
    assert "Досягнуто ліміт" in exc_info.value.detail


def test_buy_book_already_purchased(session, monkeypatch):
    monkeypatch.setattr(
        "db.users_repo.load_config",
        lambda: _fake_config(store_open=True, max_books_per_user=5),
    )

    user = User(
        first_name="Ivan",
        last_name="Test",
        email="ivan@example.com",
        hashed_password="hashed",
        balance=Decimal("200.00"),
    )
    book = Book(
        title="Test Book",
        description=None,
        year_published=2024,
        price=50.0,
        stock=10,
    )

    session.add_all([user, book])
    session.commit()
    session.refresh(user)
    session.refresh(book)

    repo = UserRepo(session)

    # перша покупка — успішна
    repo.buy_book(user_id=user.id, book=book)

    # Act / Assert: друга покупка тієї ж книги
    with pytest.raises(HTTPException) as exc_info:
        repo.buy_book(user_id=user.id, book=book)

    assert exc_info.value.status_code == 400
    assert "User already purchased this book" in exc_info.value.detail


def test_buy_book_out_of_stock(session, monkeypatch):
    monkeypatch.setattr(
        "db.users_repo.load_config",
        lambda: _fake_config(store_open=True),
    )

    user = User(
        first_name="Ivan",
        last_name="Test",
        email="ivan@example.com",
        hashed_password="hashed",
        balance=Decimal("200.00"),
    )
    book = Book(
        title="Empty Book",
        description=None,
        year_published=2024,
        price=50.0,
        stock=0,  # немає на складі
    )

    session.add_all([user, book])
    session.commit()
    session.refresh(user)
    session.refresh(book)

    repo = UserRepo(session)


    with pytest.raises(HTTPException) as exc_info:
        repo.buy_book(user_id=user.id, book=book)

    assert exc_info.value.status_code == 400
    assert "out of stock" in exc_info.value.detail


def test_buy_book_not_enough_funds(session, monkeypatch):
    monkeypatch.setattr(
        "db.users_repo.load_config",
        lambda: _fake_config(store_open=True),
    )

    user = User(
        first_name="Ivan",
        last_name="Test",
        email="ivan@example.com",
        hashed_password="hashed",
        balance=Decimal("10.00"),  # мало грошей
    )
    book = Book(
        title="Expensive Book",
        description=None,
        year_published=2024,
        price=50.0,
        stock=10,
    )

    session.add_all([user, book])
    session.commit()
    session.refresh(user)
    session.refresh(book)

    repo = UserRepo(session)


    with pytest.raises(HTTPException) as exc_info:
        repo.buy_book(user_id=user.id, book=book)

    assert exc_info.value.status_code == 400
    assert "Not enough funds" in exc_info.value.detail
