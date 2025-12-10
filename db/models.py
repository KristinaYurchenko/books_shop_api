from decimal import Decimal
from sqlalchemy import (
    Integer,
    String,
    ForeignKey,
    Table,
    Column,
    Numeric, Float,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
    declarative_base,
)



Base = declarative_base()

# Зв’язок багато-до-багатьох між книгами і авторами
book_author = Table(
    "book_author",
    Base.metadata,
    Column("book_id", ForeignKey("books.id"), primary_key=True),
    Column("author_id", ForeignKey("authors.id"), primary_key=True),
)

user_book_purchase = Table(
    "user_book_purchase",
    Base.metadata,
    Column("users_id", ForeignKey("users.id"), primary_key=True),
    Column("book_id", ForeignKey("books.id"), primary_key=True),
)





class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    balance: Mapped[Decimal] = mapped_column(
       Numeric(10,2),
       nullable = False,
       default = 0
   )

    purchased_books: Mapped[list["Book"]] = relationship(
        "Book",
        secondary=user_book_purchase,
        back_populates="buyers",
    )


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)

    biography: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    books: Mapped[list["Book"]] = relationship(
        "Book",
        secondary=book_author,
        back_populates="authors"
    )

class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    year_published: Mapped[int | None] = mapped_column(Integer, nullable=True)

    price: Mapped[float] = mapped_column(Float, nullable=False)
    stock: Mapped[int] = mapped_column(Integer, nullable=False)

    # Зв’язок багато-до-багатьох з авторами
    authors: Mapped[list[Author]] = relationship(
        "Author",
        secondary=book_author,
        back_populates="books"
    )

    buyers: Mapped[list[User]] = relationship(
        "User",
        secondary=user_book_purchase,
        back_populates="purchased_books",
    )