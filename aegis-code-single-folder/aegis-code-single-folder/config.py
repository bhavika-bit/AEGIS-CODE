import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    anthropic_model: str = os.getenv("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    sandbox_url: str = os.getenv("SANDBOX_URL", "http://sandbox-manager:8090")
    database_path: str = os.getenv("DATABASE_PATH", "/data/aegis.db")
    max_code_chars: int = int(os.getenv("MAX_CODE_CHARS", "30000"))
    max_review_chars: int = int(os.getenv("MAX_REVIEW_CHARS", "30000"))

settings = Settings()
