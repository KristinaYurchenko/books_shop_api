import pytest
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from db.author_repo import AuthorRepo
from db.models import Author


def test_create_author_success(session):
    # Arrange
    repo = AuthorRepo(session)
    author = Author(first_name="Stephen", last_name="King", biography="Bio")

    # Act
    created = repo.create_author(author)

    # Assert
    assert created.id is not None
    assert created.first_name == "Stephen"
    assert created.last_name == "King"


def test_create_author_invalid_null_first_name(session):
    """
    Негативний сценарій створення: порушення NOT NULL для first_name.
    Очікуємо IntegrityError від БД.
    """
    # Arrange
    repo = AuthorRepo(session)
    author = Author(first_name=None, last_name="King", biography="Bio")

    # Act / Assert
    with pytest.raises(IntegrityError):
        repo.create_author(author)


def test_get_author_by_id_success(session):
    # Arrange
    repo = AuthorRepo(session)
    author = Author(first_name="Test", last_name="Author")
    session.add(author)
    session.commit()
    session.refresh(author)

    # Act
    result = repo.get_author_by_id(author.id)

    # Assert
    assert result.id == author.id
    assert result.first_name == "Test"


def test_get_author_by_id_not_found(session):
    # Arrange
    repo = AuthorRepo(session)

    # Act / Assert
    with pytest.raises(HTTPException) as exc_info:
        repo.get_author_by_id(9999)

    assert exc_info.value.status_code == 404
    assert "Author not found" in exc_info.value.detail


def test_update_author_success(session):
    # Arrange
    repo = AuthorRepo(session)
    author = Author(first_name="Old", last_name="Name")
    session.add(author)
    session.commit()
    session.refresh(author)

    author.first_name = "New"
    author.last_name = "Name"

    # Act
    updated = repo.update_author(author)

    # Assert
    assert updated.first_name == "New"
    # перевіряємо, що в БД теж оновилось
    fresh = repo.get_author_by_id(author.id)
    assert fresh.first_name == "New"


def test_update_author_invalid_null_first_name(session):
    """
    Негативний сценарій оновлення: робимо first_name = None,
    що порушує NOT NULL, очікуємо IntegrityError.
    """
    # Arrange
    repo = AuthorRepo(session)
    author = Author(first_name="Valid", last_name="Author")
    session.add(author)
    session.commit()
    session.refresh(author)

    # робимо некоректні дані
    author.first_name = None

    # Act / Assert
    with pytest.raises(IntegrityError):
        repo.update_author(author)


def test_delete_author_success(session):
    # Arrange
    repo = AuthorRepo(session)
    author = Author(first_name="To", last_name="Delete")
    session.add(author)
    session.commit()
    session.refresh(author)
    author_id = author.id

    # Act
    repo.delete_by_id(author_id)

    # Assert
    with pytest.raises(HTTPException) as exc_info:
        repo.get_author_by_id(author_id)
    assert exc_info.value.status_code == 404


def test_delete_author_not_found(session):
    # Arrange
    repo = AuthorRepo(session)

    # Act / Assert
    with pytest.raises(HTTPException) as exc_info:
        repo.delete_by_id(9999)

    assert exc_info.value.status_code == 404
    assert "Author not found" in exc_info.value.detail
