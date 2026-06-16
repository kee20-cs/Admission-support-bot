import mysql.connector
import redis as redis_lib
import os
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

# Redis client — returns None if Redis is not configured (graceful fallback)
_redis_client = None

def get_redis():
    global _redis_client
    if _redis_client is not None:
        return _redis_client

    redis_url = os.getenv("REDIS_URL")
    if not redis_url:
        return None  # Redis not configured — chat will fall back to DB only

    try:
        _redis_client = redis_lib.from_url(redis_url, decode_responses=False)
        _redis_client.ping()  # Confirm connection works
        return _redis_client
    except Exception:
        return None  # Redis unavailable — fail silently, use DB
