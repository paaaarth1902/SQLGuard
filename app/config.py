# from functools import lru_cache
# import os
# from dotenv import load_dotenv
# from pydantic_settings import BaseSettings

# load_dotenv()

# class Setttings(BaseSettings):
#     database_url: str = os.getenv("DATABASE_URL")
#     redis_url: str = os.getenv("REDIS_URL")
#     postgres_db: str = os.getenv("POSTGRES_DB")
#     postgres_user: str = os.getenv("POSTGRES_USER")
#     postgres_password: str = os.getenv("POSTGRES_PASSWORD")

# @lru_cache
# def get_settings() -> Setttings:
#     return Setttings()
      
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str
    REDIS_URL: str
    OPENAI_API_KEY: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

@lru_cache
def get_settings() -> Settings:
    return Settings()

settigs = get_settings()