from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi import Depends
from sqlalchemy.orm import Session

from db.author_repo import AuthorRepo
from db.book_repo import BookRepo
from db.users_repo import UserRepo

DATABASE_URL = "postgresql+psycopg2://myuser:mypassword@localhost:5432/mydb"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def get_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_book_repo(session: Session = Depends(get_session)) -> BookRepo:
    return BookRepo(session)

def get_author_repo(session: Session = Depends(get_session)) -> AuthorRepo:
    return AuthorRepo(session)

def get_user_repo(session: Session = Depends(get_session)) -> UserRepo:
    return UserRepo(session)


