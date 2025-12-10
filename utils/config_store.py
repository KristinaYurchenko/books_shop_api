from functools import lru_cache
from pathlib import Path
import json

from pydantic import BaseModel


class StoreConfig(BaseModel):
    # Чи відкритий магазин для покупок
    store_open: bool = True
    # Максимальна кількість книг, які може купити один користувач
    max_books_per_user: int = 10
    hide_expensive_books: bool = False
    expensive_price_threshold: float = 500.0
    hide_out_of_stock: bool = False


# Шлях до config.json (лежить поруч з main.py / config_store.py)
CONFIG_PATH = Path(__file__).resolve().parent / "config.json"


@lru_cache
def load_config() -> StoreConfig:
    """
    Зчитує конфіг з файлу config.json і кешує результат.
    """
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return StoreConfig(**data)


def save_config(config: StoreConfig) -> None:
    """
    Зберігає конфіг у файл і очищає кеш.
    """
    with CONFIG_PATH.open("w", encoding="utf-8") as f:
        json.dump(config.model_dump(), f, ensure_ascii=False, indent=2)

    # очищаємо кеш, щоб наступний load_config перечитав файл
    load_config.cache_clear()


def update_config_partial(**fields) -> StoreConfig:
    """
    Часткове оновлення конфіга (PATCH).
    None ігноруємо.
    """
    current = load_config()
    data = current.model_dump()

    for key, value in fields.items():
        if value is not None and key in data:
            data[key] = value

    new_config = StoreConfig(**data)
    save_config(new_config)
    return new_config
