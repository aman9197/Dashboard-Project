import os
from pydantic import Field, ConfigDict
from pydantic_settings import BaseSettings

# Check for .env file location relative to parent of app/
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env_file_path = os.path.join(BASE_DIR, ".env")

class Settings(BaseSettings):
    groq_api_key: str = Field(default="", validation_alias="GROQ_API_KEY")
    entra_client_id: str = Field(default="", validation_alias="ENTRA_CLIENT_ID")
    entra_client_secret: str = Field(default="", validation_alias="ENTRA_CLIENT_SECRET")
    entra_tenant_id: str = Field(default="common", validation_alias="ENTRA_TENANT_ID")
    redirect_uri: str = Field(default="http://localhost:8000/api/auth/callback", validation_alias="REDIRECT_URI")
    secret_key: str = Field(default="change-me-in-production-1234567890", validation_alias="SECRET_KEY")

    model_config = ConfigDict(
        env_file=env_file_path,
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

