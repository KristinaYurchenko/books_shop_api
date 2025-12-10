# tests/test_user_repo_buy_book.py
from decimal import Decimal

import pytest
from fastapi import HTTPException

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


def test_buy_book_success(session, monkeypatch):
    # Arrange
    # Підміняємо конфіг, щоб магазин був відкритий і ліміт нормальний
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

    # баланс зменшився
    assert updated_user.balance == Decimal("50.0")
    # stock зменшився
    assert book.stock == 9


def test_buy_book_store_closed(session, monkeypatch):
    # Arrange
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

    # Act / Assert
    with pytest.raises(HTTPException) as exc_info:
        repo.buy_book(user_id=user.id, book=book)

    assert exc_info.value.status_code == 503
    assert "Магазин тимчасово зачинений" in exc_info.value.detail


def test_buy_book_reach_max_books_per_user(session, monkeypatch):
    # Arrange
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

    # Спочатку купуємо одну книгу
    repo.buy_book(user_id=user.id, book=first_book)

    # Act / Assert: друга покупка має впертись у ліміт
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
    # Arrange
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

    # Act / Assert
    with pytest.raises(HTTPException) as exc_info:
        repo.buy_book(user_id=user.id, book=book)

    assert exc_info.value.status_code == 400
    assert "out of stock" in exc_info.value.detail


def test_buy_book_not_enough_funds(session, monkeypatch):
    # Arrange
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

    # Act / Assert
    with pytest.raises(HTTPException) as exc_info:
        repo.buy_book(user_id=user.id, book=book)

    assert exc_info.value.status_code == 400
    assert "Not enough funds" in exc_info.value.detail
