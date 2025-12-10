import redis.asyncio as redis
# utils/cache.py
from fastapi_cache import FastAPICache


cache_redis_client = redis.from_url("redis://localhost:6379", decode_responses=True)

async def invalidate_books_cache():
    await cache_redis_client.delete("books:list")
    print("CACHE DELETED")
