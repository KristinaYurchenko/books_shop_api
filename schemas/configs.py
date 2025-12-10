from pydantic import BaseModel, Field


class StoreConfigRead(BaseModel):
    store_open: bool
    max_books_per_user: int
    hide_expensive_books: bool
    expensive_price_threshold: float
    hide_out_of_stock: bool


class StoreConfigUpdate(BaseModel):
    store_open: bool | None = Field(default=None)
    max_books_per_user: int | None = Field(default=None, ge=1)
    hide_expensive_books:bool | None = Field(default=None)
    expensive_price_threshold: float | None = Field(default=None, ge=0)
    hide_out_of_stock: bool | None = None