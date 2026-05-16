import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    SECRET_KEY: str = os.getenv("SECRET_KEY", "eduguide-secret-key")
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "eduguide-jwt-secret")
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
    AUTO_BOOTSTRAP_DB: bool = os.getenv("AUTO_BOOTSTRAP_DB", "false").strip().lower() == "true"

    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: int = int(os.getenv("DB_PORT", "3307"))
    DB_NAME: str = os.getenv("DB_NAME", "eduguide")
    DB_USER: str = os.getenv("DB_USER", "root")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "root")

    DATABASE_URL: str = os.getenv("DATABASE_URL", "").strip()

    SQLALCHEMY_DATABASE_URI: str = DATABASE_URL or (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}"
        f"@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
    )