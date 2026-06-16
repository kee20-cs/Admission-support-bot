from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from database import get_connection, get_redis
import os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

API_KEY = os.getenv("API_KEY")

# Redis cache TTL in seconds (default: 1 hour)
CACHE_TTL = int(os.getenv("REDIS_CACHE_TTL", 3600))

class Message(BaseModel):
    text: str

@router.post("/chat")
def chat(msg: Message, x_api_key: str = Header(None)):

    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")

    user_input = msg.text.lower()
    cache_key = f"faq:{user_input}"

    # 1. Try Redis cache first
    redis = get_redis()
    if redis:
        cached = redis.get(cache_key)
        if cached:
            return {"reply": cached.decode("utf-8"), "source": "cache"}

    # 2. Cache miss — query the database
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT answer FROM faqs WHERE LOWER(question) LIKE %s",
            (f"%{user_input}%",)
        )
        result = cursor.fetchone()
        conn.close()

        if result:
            answer = result[0]
            # Store result in Redis for future requests
            if redis:
                redis.setex(cache_key, CACHE_TTL, answer)
            return {"reply": answer, "source": "db"}
        else:
            return {"reply": "Sorry, I couldn't find an answer to your question."}

    except Exception as e:
        return {"reply": "Database not connected yet. Please try again later."}
