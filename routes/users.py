from typing import List

from fastapi import APIRouter, Depends, HTTPException
from starlette import status

from db.book_repo import BookRepo
from db.config import get_book_repo, get_user_repo
from db.models import User
from db.users_repo import UserRepo
from schemas.users import UserRead, UserCreate, UserPatch, UserUpdate, BookPurchase

user_router= APIRouter(tags=["Users"])

@user_router.get("/users/", response_model=List[UserRead])
def list_users(repo: UserRepo = Depends(get_user_repo)):
    users = repo.list_users()
    return users

@user_router.get("/user/{user_id}", response_model= UserRead)
def get_user(user_id: int, repo: UserRepo =Depends(get_user_repo)):
    user = repo.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user



@user_router.post("/user/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(user_create: UserCreate, repo: UserRepo = Depends(get_user_repo)):
    user = User(
        first_name=user_create.first_name,
        last_name=user_create.last_name,
        email= str(user_create.email),
        hashed_password=user_create.password,
        balance=user_create.balance,
    )
    created_user = repo.create_user(user=user)
    return created_user



@user_router.put("/user/{user_id}", response_model=UserRead)
def update_user(
    user_id: int,
    user_update: UserUpdate,
    repo: UserRepo = Depends(get_user_repo)
):
    user = repo.get_user_by_id(user_id)

    user.email = str(user_update.email)
    user.first_name = user_update.first_name
    user.last_name = user_update.last_name

    updated_user = repo.update_user(user)
    return updated_user



@user_router.patch("/user/{user_id}", response_model=UserRead)
def patch_user(
    user_id: int,
    user_patch: UserPatch,
    repo: UserRepo = Depends(get_user_repo)
):
    user = repo.get_user_by_id(user_id)

    if user_patch.email is not None:
        user.email = str(user_patch.email)

    if user_patch.first_name is not None:
        user.first_name = user_patch.first_name

    if user_patch.last_name is not None:
        user.last_name = user_patch.last_name

    updated_user = repo.update_user(user)
    return updated_user

@user_router.post("/user/{user_id}/buy_book", response_model=UserRead)
def buy_book(
    user_id: int,
    purchased_book: BookPurchase,
    user_repo: UserRepo = Depends(get_user_repo),
    book_repo: BookRepo = Depends(get_book_repo),
):
    # 404, якщо користувача немає
    user_repo.get_user_by_id(user_id=user_id)

    book = book_repo.get_by_id(book_id=purchased_book.book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    updated_user = user_repo.buy_book(user_id=user_id, book=book)
    return updated_user


@user_router.delete("/user/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, repo: UserRepo = Depends(get_user_repo)):
    repo.delete_by_id(user_id)
    return None

#
# @user_router.patch("/user/{user_id}/borrow_book", response_model=UserRead)
# def borrow_book(
#     user_id: int,
#     borrowed_book: BorrowedBook,
#     user_repo: UserRepo = Depends(get_user_repo),
#     book_repo: BookRepo = Depends(get_book_repo)
# ):
#     # кине 404, якщо користувача немає
#     user_repo.get_user_by_id(user_id=user_id)
#
#     book = book_repo.get_by_id(book_id=borrowed_book.book_id)
#     if not book:
#         raise HTTPException(status_code=404, detail="Book not found")
#
#     # опційно: перевірка, що книга ще не позичена
#     if book.borrower_id is not None:
#         raise HTTPException(status_code=400, detail="Book is already borrowed")
#
#     book_repo.borrow_book(user_id=user_id, book_id=borrowed_book.book_id)
#     return user_repo.get_user_by_id(user_id=user_id)
#
#
# @user_router.delete("/user/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
# def delete_user(user_id: int, repo: UserRepo = Depends(get_user_repo)):
#     repo.delete_by_id(user_id)
#     return None
#
#
# @user_router.patch("/user/{user_id}/return_book", response_model=UserRead)
# def return_book(
#     user_id: int,
#     borrowed_book: BorrowedBook,
#     user_repo: UserRepo = Depends(get_user_repo),
#     book_repo: BookRepo = Depends(get_book_repo)
# ):
#     # кине 404, якщо користувача немає
#     user_repo.get_user_by_id(user_id=user_id)
#
#     book = book_repo.get_by_id(book_id=borrowed_book.book_id)
#     if not book:
#         raise HTTPException(status_code=404, detail="Book not found")
#
#     # опційно: перевірка, що книга ще не позичена
#     if book.borrower_id != user_id:
#         raise HTTPException(status_code=400, detail="User wasn`t borrow this book")
#
#
#     book_repo.return_book(book_id=borrowed_book.book_id)
#     return user_repo.get_user_by_id(user_id=user_id)