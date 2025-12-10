from typing import List, Optional

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from db.models import Book, Author, User



class BookRepo:
    def __init__(self, session: Session):
        self.session = session


    def get_by_id(self, book_id: int) -> Optional[Book]:
        stmt = select(Book).options(joinedload(Book.authors)).where(Book.id == book_id)
        result = self.session.execute(stmt).scalars().first()
        return result

    def list_all(self) -> List[Book]:
        stmt = select(Book).options(joinedload(Book.authors))
        result = self.session.execute(stmt).unique().scalars().all()
        return result

    def create(self, book: Book, author_ids: List[int] = []) -> Book:
        # Завантажуємо авторів з бази за id
        authors = self.session.query(Author).filter(Author.id.in_(author_ids)).all()

        found_author_ids = {author.id for author in authors}
        missing_ids = set(author_ids) - found_author_ids

        if missing_ids:
            raise HTTPException(
                status_code=400,
                detail=f"Автор(и) з id {sorted(missing_ids)} не знайдені"
            )

        book.authors = authors
        self.session.add(book)
        self.session.commit()
        self.session.refresh(book)
        return book

    def update(self, book: Book) -> Book:
        self.session.commit()
        self.session.refresh(book)
        return book

    def delete_by_id(self, book_id: int) -> None:

        book = self.get_by_id(book_id)
        if not book:
            raise HTTPException(status_code=404, detail="Book not found")
        self.session.delete(book)
        self.session.commit()


    def get_user_by_id(self, user_id: int) -> Optional[User]:
        stmt = select(User).where(User.id == user_id)
        result = self.session.execute(stmt).scalars().first()
        return result

    def list_users(self) -> List[User]:
        stmt = select(User)
        result = self.session.execute(stmt).scalars().all()
        return result




    def list_books_with_authors(self) -> List[Book]:
        stmt = select(Book).options(joinedload(Book.authors))
        result = self.session.execute(stmt).scalars().all()
        return result
    #
    # def list_books_borrowed_by_user(self, user_id: int) -> List[Book]:
    #     stmt = select(Book).where(Book.borrower_id == user_id)
    #     result = self.session.execute(stmt).scalars().all()
    #     return result
    #
    # def borrow_book(self, user_id: int, book_id: int) -> Book:
    #     book = self.get_by_id(book_id=book_id)
    #     if not book:
    #         raise HTTPException(status_code=404, detail="Book not found")
    #     book.borrower_id = user_id
    #     self.session.commit()
    #     self.session.refresh(book)
    #     return book
    #
    # def return_book(self, book_id: int) -> Book:
    #     book = self.get_by_id(book_id=book_id)
    #     if not book:
    #         raise HTTPException(status_code=404, detail="Book not found")
    #     book.borrower_id = None
    #     self.session.commit()
    #     self.session.refresh(book)
    #     return book
    #
