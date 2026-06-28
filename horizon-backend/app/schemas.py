"""Schémas Pydantic (validation entrée/sortie)."""
from typing import Any

from pydantic import BaseModel, Field


# ---- Compte (clé d'accès) ----
class MeOut(BaseModel):
    id: int
    label: str


# ---- État (sync phase 1) ----
class StateOut(BaseModel):
    revision: int
    state: dict[str, Any]


class StateIn(BaseModel):
    # Révision sur laquelle se base le client (concurrence optimiste).
    base_revision: int = Field(ge=0)
    state: dict[str, Any]


# ---- Médias ----
class PresignIn(BaseModel):
    content_type: str = Field(default="image/jpeg")
    ext: str = Field(default="jpg", max_length=8)


class PresignOut(BaseModel):
    upload_url: str
    key: str
    public_url: str
    method: str = "PUT"
