import json

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi_cache.decorator import cache
from starlette import status

from db.book_repo import BookRepo
from db.config import get_book_repo
from db.models import Book, Author
from schemas.books import BookRead, BookCreate, BookUpdate, BookPatch
from utils.cache import invalidate_books_cache, cache_redis_client
from utils.config_store import load_config

router = APIRouter(tags=["Books"])

BOOKS_LIST_CACHE_KEY = "books:list"

@router.get("/books/", response_model=list[BookRead])
async def list_books(repo=Depends(get_book_repo)):
    config = load_config()

    cached = await cache_redis_client.get(BOOKS_LIST_CACHE_KEY)
    if cached:
        print("FROM CACHE")
        return json.loads(cached)

    print("NO CACHE → querying DB")

    books = repo.list_all()

    books_data = [BookRead.model_validate(b).model_dump() for b in books]

    await cache_redis_client.set(BOOKS_LIST_CACHE_KEY, json.dumps(books_data))

    if config.hide_expensive_books:
        books_data = [
            b for b in books_data
            if b["price"] <= config.expensive_price_threshold
        ]

    if config.hide_out_of_stock:
        books_data = [b for b in books_data if b["stock"] > 0]

    return books_data


@router.get("/book/{book_id}", response_model=BookRead)

async def get_book(
    book_id: int,
    repo: BookRepo = Depends(get_book_repo),
):
    book = repo.get_by_id(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    print(f"NO CACHE for /book/{book_id}")
    return book



@router.post("/book/", response_model=BookRead, status_code=status.HTTP_201_CREATED)
async def create_book(
    book_create: BookCreate,
    repo: BookRepo = Depends(get_book_repo),
):
    book_data = book_create.model_dump(exclude={"author_ids"})
    book = Book(**book_data)

    created_book = repo.create(book=book, author_ids=book_create.author_ids)

    await invalidate_books_cache()
    return created_book


@router.put("/books/{book_id}", response_model=BookRead)
async def update_book(
    book_id: int,
    data: BookUpdate,
    repo: BookRepo = Depends(get_book_repo),
):
    book = repo.get_by_id(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    book.title = data.title
    book.description = data.description
    book.year_published = data.year_published

    authors = repo.session.query(Author).filter(Author.id.in_(data.author_ids)).all()
    book.authors = authors

    updated = repo.update(book)

    await invalidate_books_cache()
    return updated


@router.patch("/books/{book_id}", response_model=BookRead)
async def patch_book(
    book_id: int,
    data: BookPatch,
    repo: BookRepo = Depends(get_book_repo),
):
    book = repo.get_by_id(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    if data.title is not None:
        book.title = data.title
    if data.description is not None:
        book.description = data.description
    if data.year_published is not None:
        book.year_published = data.year_published
    if data.author_ids is not None:
        authors = repo.session.query(Author).filter(Author.id.in_(data.author_ids)).all()
        book.authors = authors

    updated = repo.update(book)

    await invalidate_books_cache()
    return updated


@router.delete("/books/{book_id}")
async def delete_book(
    book_id: int,
    repo: BookRepo = Depends(get_book_repo),
):
    repo.delete_by_id(book_id)
    await invalidate_books_cache()
    return {"message": "Книжка успішно видалена"}
