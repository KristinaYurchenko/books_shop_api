from fastapi import APIRouter, Depends, HTTPException, Header, status

# from config_store import load_config, update_config_partial
from schemas.configs import StoreConfigRead, StoreConfigUpdate
from utils.config_store import load_config, update_config_partial

config_router = APIRouter(tags=["Config"])

# Дуже простий "захист" — можна замінити токен або взагалі прибрати
ADMIN_TOKEN = "secret-admin-token"


def verify_admin(x_admin_token: str = Header(..., alias="X-Admin-Token")):
    if x_admin_token != ADMIN_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: invalid admin token",
        )


@config_router.get("/config", response_model=StoreConfigRead, dependencies=[Depends(verify_admin)])
def get_config():
    """
    Отримати поточну конфігурацію магазину.
    """
    return load_config()


@config_router.patch("/config", response_model=StoreConfigRead, dependencies=[Depends(verify_admin)])
def patch_config(update: StoreConfigUpdate):
    """
    Частково оновити конфігурацію (store_open / max_books_per_user).
    """
    new_config = update_config_partial(
        store_open=update.store_open,
        max_books_per_user=update.max_books_per_user,
        hide_expensive_books = update.hide_expensive_books,
        expensive_price_threshold = update.expensive_price_threshold,
        hide_out_of_stock=update.hide_out_of_stock,
    )
    return new_config

