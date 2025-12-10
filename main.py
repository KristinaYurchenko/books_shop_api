from fastapi import FastAPI
import redis.asyncio as redis
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from contextlib import asynccontextmanager

from routes import books, authors, users
from routes.config_router import config_router

REDIS_URL = "redis://localhost:6379"





# 👉 lifespan передається сюди!
app = FastAPI()

# 👉 Тільки після init підключаємо роутери
app.include_router(books.router)
app.include_router(authors.author_router)
app.include_router(users.user_router)
app.include_router(config_router)