# tests/test_book_repo.py
import pytest
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from db.book_repo import BookRepo
from db.models import Book, Author


def test_create_book_success(session):
    # Arrange
    repo = BookRepo(session)

    # спочатку створюємо автора, щоб id був валідним
    author = Author(first_name="Stephen", last_name="King", biography=None)
    session.add(author)
    session.commit()
    session.refresh(author)

    book = Book(
        title="The Shining",
        description="Horror novel",
        year_published=1977,
        price=100.0,
        stock=5,
    )

    # Act
    created = repo.create(book=book, author_ids=[author.id])

    # Assert
    assert created.id is not None
    assert created.title == "The Shining"
    assert len(created.authors) == 1
    assert created.authors[0].id == author.id


def test_create_book_author_not_found(session):
    """
    Негативний сценарій створення книги:
    передаємо неіснуючий author_id → HTTP 400.
    """
    # Arrange
    repo = BookRepo(session)

    book = Book(
        title="Unknown Author Book",
        description=None,
        year_published=2024,
        price=50.0,
        stock=10,
    )

    # Act / Assert
    with pytest.raises(HTTPException) as exc_info:
        repo.create(book=book, author_ids=[9999])

    assert exc_info.value.status_code == 400
    assert "Автор(и) з id [9999] не знайдені" in exc_info.value.detail


def test_get_book_by_id_success(session):
    # Arrange
    repo = BookRepo(session)

    book = Book(
        title="Existing Book",
        description="Desc",
        year_published=2020,
        price=80.0,
        stock=3,
    )
    session.add(book)
    session.commit()
    session.refresh(book)

    # Act
    result = repo.get_by_id(book.id)

    # Assert
    assert result is not None
    assert result.id == book.id
    assert result.title == "Existing Book"


def test_get_book_by_id_not_found(session):
    """
    Негативний сценарій читання: get_by_id повертає None,
    якщо книги немає.
    """
    # Arrange
    repo = BookRepo(session)

    # Act
    result = repo.get_by_id(9999)

    # Assert
    assert result is None


def test_update_book_success(session):
    # Arrange
    repo = BookRepo(session)

    author = Author(first_name="Author", last_name="One", biography=None)
    session.add(author)
    session.commit()
    session.refresh(author)

    book = Book(
        title="Old Title",
        description="Old desc",
        year_published=2020,
        price=60.0,
        stock=4,
    )
    session.add(book)
    session.commit()
    session.refresh(book)

    # змінюємо дані
    book.title = "New Title"
    book.description = "New desc"
    # привʼязуємо автора
    book.authors = [author]

    # Act
    updated = repo.update(book)

    # Assert
    assert updated.title == "New Title"
    assert updated.description == "New desc"
    assert len(updated.authors) == 1
    assert updated.authors[0].id == author.id

    fresh = repo.get_by_id(book.id)
    assert fresh.title == "New Title"
    assert fresh.description == "New desc"


def test_update_book_invalid_null_title(session):
    """
    Негативний сценарій оновлення: title = None (NOT NULL поле)
    → очікуємо IntegrityError від БД.
    """
    # Arrange
    repo = BookRepo(session)

    book = Book(
        title="Valid Title",
        description=None,
        year_published=2024,
        price=50.0,
        stock=2,
    )
    session.add(book)
    session.commit()
    session.refresh(book)

    # робимо некоректні дані
    book.title = None

    # Act / Assert
    with pytest.raises(IntegrityError):
        repo.update(book)


def test_delete_book_success(session):
    # Arrange
    repo = BookRepo(session)

    book = Book(
        title="To Delete",
        description=None,
        year_published=2019,
        price=30.0,
        stock=1,
    )
    session.add(book)
    session.commit()
    session.refresh(book)
    book_id = book.id

    # Act
    repo.delete_by_id(book_id)

    # Assert: тепер get_by_id має повернути None
    result = repo.get_by_id(book_id)
    assert result is None


def test_delete_book_not_found(session):
    """
    Негативний сценарій видалення: видаляємо неіснуючу книгу →
    HTTPException(404, "Book not found").
    """
    # Arrange
    repo = BookRepo(session)

    # Act / Assert
    with pytest.raises(HTTPException) as exc_info:
        repo.delete_by_id(9999)

    assert exc_info.value.status_code == 404
    assert "Book not found" in exc_info.value.detail
