from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal
from dotenv import load_dotenv


load_dotenv()

class Settings(BaseSettings):
    DATABASE_URL: str = Field(
        default="postgresql://energy_admin:grid_secure_password@localhost:5432/grid_intelligence"
    )
    EMBEDDING_PROVIDER: Literal["gemini"] = "gemini"
    
    GEMINI_API_KEY: str = Field(..., validation_alias="GEMINI_API_KEY")
    EMBEDDING_MODEL: str = "gemini-embedding-001"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()