"""Point d'entrée FastAPI de l'API Horizon."""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select

from .config import settings
from .database import Base, SessionLocal, engine
from .models import User, UserState
from .routers import auth, media, state
from .security import generate_key, hash_key

# Création des tables au démarrage (dev/NAS). En prod stricte : Alembic.
Base.metadata.create_all(bind=engine)


def provision_access_keys() -> None:
    """Crée un utilisateur par clé d'accès configurée.

    Si aucune clé n'est fournie (`ACCESS_KEYS` vide), on en génère une et on
    l'écrit dans `auto_key_file` (persistant entre redémarrages). Pratique pour
    un démarrage « zéro config » sur NAS : la clé est lisible dans ce fichier.
    """
    keys: list[str] = [k.strip() for k in settings.access_keys.split(",") if k.strip()]

    if not keys:
        if os.path.exists(settings.auto_key_file):
            with open(settings.auto_key_file) as fh:
                keys = [fh.read().strip()]
        else:
            key = generate_key()
            os.makedirs(os.path.dirname(os.path.abspath(settings.auto_key_file)), exist_ok=True)
            with open(settings.auto_key_file, "w") as fh:
                fh.write(key)
            keys = [key]
            print("\n" + "=" * 64)
            print("  Horizon — clé d'accès générée (à coller dans l'app) :")
            print(f"  {key}")
            print(f"  (sauvegardée dans {settings.auto_key_file})")
            print("=" * 64 + "\n")

    db = SessionLocal()
    try:
        for i, key in enumerate(keys):
            kh = hash_key(key)
            user = db.scalar(select(User).where(User.key_hash == kh))
            if user is None:
                user = User(key_hash=kh, label=f"carnet-{i + 1}")
                user.state = UserState(revision=0, data="{}")
                db.add(user)
        db.commit()
    finally:
        db.close()


provision_access_keys()

app = FastAPI(
    title="Horizon — Carnet de voyage API",
    version="0.1.0",
    description="Back-end de sauvegarde, synchronisation et partage pour l'app Horizon.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_PREFIX = "/api/v1"
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(state.router, prefix=API_PREFIX)
app.include_router(media.router, prefix=API_PREFIX)


@app.get("/health", tags=["meta"])
def health() -> dict:
    return {"status": "ok"}


# Sert les photos uploadées en local (dev/NAS). En S3, le stockage objet s'en charge.
if settings.media_backend == "local":
    os.makedirs(settings.media_local_dir, exist_ok=True)
    app.mount("/media", StaticFiles(directory=settings.media_local_dir), name="media")
