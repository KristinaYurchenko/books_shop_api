from fastapi import APIRouter, Depends, HTTPException
from typing import List

from starlette import status

from db.author_repo import AuthorRepo
from db.book_repo import BookRepo
from db.config import get_book_repo, get_author_repo
from db.models import Book, Author
from schemas.authors import AuthorRead, AuthorCreate, AuthorPatch, AuthorUpdate
from schemas.books import BookRead, BookCreate, BookUpdate, BookPatch

author_router = APIRouter(tags=["Authors"])


@author_router.get("/authors", response_model=List[AuthorRead])
def list_authors(repo: AuthorRepo = Depends(get_author_repo)):
    authors = repo.list_authors()
    return authors

@author_router.get("/authors/{author_id}", response_model=AuthorRead)
def get_author(author_id: int, repo: AuthorRepo = Depends(get_author_repo)):
    return repo.get_author_by_id(author_id)

@author_router.post("/authors/", response_model=AuthorRead, status_code=status.HTTP_201_CREATED)
def create_author(author_create: AuthorCreate, repo: AuthorRepo= Depends(get_author_repo)):
    author = Author(
        first_name = author_create.first_name,
        last_name = author_create.last_name,
        biography = author_create.biography
    )
    created_author= repo.create_author(author = author)
    return created_author

@author_router.put("/authors/{author_id}", response_model= AuthorRead)
def update_author(
        author_id: int,
        data: AuthorUpdate,
        repo: AuthorRepo= Depends(get_author_repo)

):
    author = repo.get_author_by_id(author_id)

    author.first_name= data.first_name
    author.last_name=data.last_name
    author.biography= data.biography

    author = repo.update_author(author)
    return author

@author_router.patch("/authors/{author_id}", response_model= AuthorRead)
def patch_author(
        author_id: int,
        data: AuthorPatch,
        repo: AuthorRepo = Depends(get_author_repo)
):
    author = repo.get_author_by_id(author_id)


    if data.first_name is not None:
        author.first_name = data.first_name
    if data.last_name is not None:
        author.last_name = data.last_name
    if data.biography is not None:
        author.biography = data.biography

    updated = repo.update_author(author)
    return updated

@author_router.delete("/authors/{author_id}")
def delete_author(author_id: int, repo: AuthorRepo = Depends(get_author_repo)):
    repo.delete_by_id(author_id)
    return {"message": "Автора видалено"}