from pydantic import BaseModel, Field, field_validator
from typing import Optional


class AuthorBase(BaseModel):
    first_name: Optional[str] = Field(default=None, max_length=100)
    last_name: Optional[str] = Field(default=None, max_length=100)
    biography: Optional[str] = Field(default=None, max_length=1000)

    @field_validator("first_name")
    def validate_first_name(cls, v):
        if v is not None and not v.strip():
            raise ValueError("Ім'я не може бути порожнім або лише пробілами")
        return v.strip() if isinstance(v, str) else v

    @field_validator("last_name")
    def validate_last_name(cls, v):
        if v is not None and not v.strip():
            raise ValueError("Прізвище не може бути порожнім або лише пробілами")
        return v.strip() if isinstance(v, str) else v


class AuthorCreate(AuthorBase):
    first_name: str
    last_name: str


class AuthorUpdate(AuthorBase):
    pass


class AuthorPatch(AuthorBase):
    pass


class AuthorRead(BaseModel):
    id: int
    first_name: str
    last_name: str
    biography: Optional[str] = None

    class Config:
        from_attributes = True
