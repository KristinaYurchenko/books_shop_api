from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from db.models import Book, Author, User
from utils.config_store import load_config


class UserRepo:
    def __init__(self, session: Session):
        self.session = session

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        stmt = (
            select(User)
            .where(User.id == user_id)
            .options(joinedload(User.purchased_books).joinedload(Book.authors))
        )
        result = self.session.execute(stmt).scalars().first()
        if not result:
            raise HTTPException(status_code=404, detail="User not found")
        return result

    def list_users(self) -> List[User]:
        stmt = (
            select(User)
            .options(joinedload(User.purchased_books).joinedload(Book.authors))
        )
        result = self.session.execute(stmt).scalars().unique().all()
        return result

    def create_user(self, user: User):
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    def update_user(self, user: User)-> User:
        self.session.commit()
        self.session.refresh(user)
        return self.get_user_by_id(user_id=user.id)

    def delete_by_id(self, user_id: int) -> None:
        user = self.get_user_by_id(user_id = user_id)
        if not user:
            raise HTTPException(status_code=404, detail = "User by this id not found")
        self.session.delete(user)
        self.session.commit()

    def buy_book(self, user_id: int, book: Book) -> User:

        config = load_config()

        # Магазин "зачинений" через конфіг
        if not config.store_open:
            raise HTTPException(
                status_code=503,
                detail="Магазин тимчасово зачинений для покупок. Спробуйте пізніше.",
            )

        user = self.get_user_by_id(user_id=user_id)

        # Перевірка ліміту куплених книг з конфігурації
        if len(user.purchased_books) >= config.max_books_per_user:
            raise HTTPException(
                status_code=400,
                detail=f"Досягнуто ліміт у {config.max_books_per_user} куплених книг для цього користувача",
            )

        user = self.get_user_by_id(user_id=user_id)

        # 1. Користувач вже купив цю книгу?
        if any(b.id == book.id for b in user.purchased_books):
            raise HTTPException(
                status_code=400,
                detail="User already purchased this book",
            )

        # 2. Перевірка наявності на складі
        if book.stock <= 0:
            raise HTTPException(
                status_code=400,
                detail="This book is out of stock",
            )

        # 3. Перевірка балансу
        if user.balance < book.price:
            raise HTTPException(
                status_code=400,
                detail="Not enough funds to buy this book",
            )

        # 4. Списуємо гроші і зменшуємо stock
        user.balance -= Decimal(str(book.price))
        book.stock -= 1

        # 5. Додаємо книгу до куплених
        user.purchased_books.append(book)

        self.session.commit()
        self.session.refresh(user)
        return user