import motor.motor_asyncio
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017"
    database_name: str = "adaptive_testing"
    openai_api_key: str = ""

    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()

class Database:
    client: motor.motor_asyncio.AsyncIOMotorClient = None
    db: motor.motor_asyncio.AsyncIOMotorDatabase = None

db = Database()

async def connect_to_mongo():
    settings = get_settings()
    db.client = motor.motor_asyncio.AsyncIOMotorClient(settings.mongodb_url)
    db.db = db.client[settings.database_name]
    print(f"Connected to MongoDB at {settings.mongodb_url}")

async def close_mongo_connection():
    db.client.close()
    print("Closed MongoDB connection")

def get_db():
    return db.db
