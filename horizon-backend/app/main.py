"""Point d'entrée FastAPI de l'API Horizon."""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import settings
from .database import Base, engine
from .routers import auth, media, state

# Création des tables au démarrage (dev). En prod : utiliser Alembic.
Base.metadata.create_all(bind=engine)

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


# Sert les photos uploadées en local (dev). En prod, le stockage objet s'en charge.
if settings.media_backend == "local":
    os.makedirs(settings.media_local_dir, exist_ok=True)
    app.mount("/media", StaticFiles(directory=settings.media_local_dir), name="media")
