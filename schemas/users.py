from pydantic import BaseModel, Field, EmailStr, field_validator
from decimal import Decimal
from typing import Optional

from schemas.books import BookRead



class UserBase(BaseModel):
    email: EmailStr
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)

    @field_validator("first_name", "last_name")
    def name_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Ім'я/Прізвище не можуть бути порожніми або містити лише пробіли")
        return v


class UserCreate(UserBase):
    password: str = Field(min_length=6, description="Пароль користувача")
    balance: Decimal = Field(ge=0, description="Початковий баланс користувача")

    @field_validator("password")
    def password_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Пароль не може бути порожнім або містити лише пробіли")
        return v


class UserUpdate(UserBase):
    balance: Optional[Decimal] = Field(default=None)



class UserPatch(BaseModel):
    email: Optional[EmailStr] = None
    first_name: Optional[str] = Field(default=None, max_length=100)
    last_name: Optional[str] = Field(default=None, max_length=100)
    balance: Optional[Decimal] = Field(default=None, ge=0)
    @field_validator("first_name", "last_name")
    def name_not_empty(cls, v):
        if v is not None and not v.strip():
            raise ValueError("Ім'я/Прізвище не можуть бути порожніми або містити лише пробіли")
        return v


class UserRead(UserBase):
    id: int
    balance: Decimal
    purchased_books: list[BookRead] = []


    class Config:
        orm_mode = True

class BookPurchase(BaseModel):
    book_id: int









