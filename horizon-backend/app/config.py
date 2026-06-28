"""Configuration centralisée (variables d'environnement / .env)."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Base de données : SQLite par défaut pour démarrer sans rien installer.
    # En prod/NAS : sqlite:////data/horizon.db  (chemin absolu = 4 slashes)
    database_url: str = "sqlite:///./horizon.db"

    # --- Authentification SANS MOT DE PASSE (clé d'accès pré-partagée) ---
    # Liste de clés séparées par des virgules. Chaque clé = un carnet/identité.
    #   - même clé sur 2 appareils  -> même carnet synchronisé
    #   - 2 clés différentes        -> 2 carnets indépendants
    # Si vide : une clé est générée au 1er démarrage et écrite dans auto_key_file.
    access_keys: str = ""
    auto_key_file: str = "./access_key.txt"

    # CORS — l'origine où l'app HTML est servie.
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:8000"]

    # Stockage des photos.
    #   "local" : disque local / dossier NAS (défaut). "s3" : stockage objet.
    media_backend: str = "local"
    media_local_dir: str = "./media"
    # URL de lecture publique des photos (GET).
    media_public_base_url: str = "http://localhost:8000/media"
    # URL de base de l'API (sert à construire l'URL d'upload PUT en local).
    api_base_url: str = "http://localhost:8000/api/v1"
    # Réglages S3 (utilisés si media_backend == "s3")
    s3_bucket: str = ""
    s3_region: str = ""
    s3_endpoint_url: str = ""


settings = Settings()
