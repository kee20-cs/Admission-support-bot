from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.chat import router as chat_router
from routes.auth import router as auth_router
from routes.speech import router as speech_router
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# Load allowed origins from .env
# In .env set: ALLOWED_ORIGINS=http://localhost:3000 for dev
#              ALLOWED_ORIGINS=https://yourdomain.com for prod
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(auth_router)
app.include_router(speech_router)

@app.get("/")
def home():
    return {"message": "Admission Bot Backend Running"}
