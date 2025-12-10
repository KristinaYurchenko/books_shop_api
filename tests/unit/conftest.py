# tests/conftest.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from db.models import Base


# -------------------------------------------------
# In-memory SQLite для юніт-тестів
# -------------------------------------------------
@pytest.fixture(scope="function")
def session():
    """
    Окрема БД для кожного тесту
    (юніт-тести → повна ізоляція)
    """
    engine = create_engine(
        "sqlite:///:memory:",
        echo=False,
    )

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    # створюємо таблиці
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
