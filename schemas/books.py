from decimal import Decimal
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List

from schemas.authors import AuthorRead




class BookBase(BaseModel):
    title: str = Field(max_length=255)
    description: Optional[str] = None
    year_published: Optional[int] = Field(default=None, ge=1000, le=2025)
    price: float = Field(gt=0, description="Ціна книги")
    stock: int = Field(ge=0, description="Кількість примірників на складі")



class BookCreate(BookBase):
    author_ids: List[int] = Field(..., description="List of author IDs")


    @field_validator("author_ids")
    def validate_ids(cls, value):
        if len(value) != len(set(value)):
            raise ValueError("author_ids must not contain duplicates")
        return value

class BookUpdate(BookBase):
    author_ids: List[int] = Field(..., description="List of author IDs")

    @field_validator("author_ids")
    def validate_ids(cls, value):
        if len(value) != len(set(value)):
            raise ValueError("author_ids must not contain duplicates")
        return value




class BookPatch(BaseModel):
    title: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = None
    year_published: Optional[int] = Field(default=None, ge=1000, le=2025)
    price:Optional[Decimal] = Field(default=None, gt=0)
    stock:Optional[int] = Field(default=None, gt=0)
    author_ids: Optional[List[int]] = None

    @field_validator("author_ids")
    def validate_ids(cls, value):
        if value is not None and len(value) != len(set(value)):
            raise ValueError("author_ids must not contain duplicates")
        return value

    @field_validator("title")
    def title_not_empty(cls, v):
        if v is not None and not v.strip():
            raise ValueError("Назва книги не може бути порожньою або містити лише пробіли")
        return v


class BookRead(BookBase):
    id: int
    authors: List[AuthorRead] = []  # тут не просто id, а повна інфа про авторів

    class Config:
        from_attributes = True




