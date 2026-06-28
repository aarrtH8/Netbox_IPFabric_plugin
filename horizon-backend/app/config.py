"""Configuration centralisée (variables d'environnement / .env)."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Base de données : SQLite par défaut pour démarrer sans rien installer.
    # En prod : postgresql+psycopg2://user:pass@host:5432/horizon
    database_url: str = "sqlite:///./horizon.db"

    # Sécurité — À CHANGER en production (openssl rand -hex 32).
    secret_key: str = "dev-secret-change-me"
    access_token_minutes: int = 15
    refresh_token_days: int = 30

    # CORS — l'origine où l'app HTML est servie.
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:8000"]

    # Stockage des photos.
    #   "local" : disque local (dev). "s3" : stockage objet S3-compatible (prod).
    media_backend: str = "local"
    media_local_dir: str = "./media"
    # URL de lecture publique des photos (GET).
    media_public_base_url: str = "http://localhost:8000/media"
    # URL de base de l'API (sert à construire l'URL d'upload PUT en local).
    api_base_url: str = "http://localhost:8000/api/v1"
    # Réglages S3 (utilisés si media_backend == "s3")
    s3_bucket: str = ""
    s3_region: str = ""
    s3_endpoint_url: str = ""  # ex : R2 / MinIO


settings = Settings()
