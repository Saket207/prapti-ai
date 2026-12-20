"""Settings. They come from environment variables or from the .env file in the main folder."""

from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", env_file_encoding="utf-8", extra="ignore")

    # Demo mode keeps everything in memory. It needs no account, no keys, and it sends no emails.
    DEMO_MODE: bool = False

    SUPABASE_URL: str = ""
    SUPABASE_ANON_KEY: str = ""
    SUPABASE_SERVICE_KEY: str = ""

    # The website that may call this server, for example https://your-site.vercel.app
    FRONTEND_URL: str = "http://localhost:3000"
    PUBLIC_API_URL: str = "http://localhost:8000"

    BREVO_API_KEY: Optional[str] = None
    BREVO_SMTP_LOGIN: Optional[str] = None
    BREVO_SMTP_PASSWORD: Optional[str] = None
    SENDER_EMAIL: Optional[str] = None


settings = Settings()
