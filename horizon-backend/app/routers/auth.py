"""Compte basé sur une clé d'accès (sans mot de passe).

Pas d'inscription ni de connexion par mot de passe : la clé EST le credential.
Le client la stocke et l'envoie en `Authorization: Bearer <clé>`.
"""
from fastapi import APIRouter, Depends

from ..deps import get_current_user
from ..models import User
from ..schemas import MeOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/me", response_model=MeOut)
def me(user: User = Depends(get_current_user)) -> User:
    """Valide la clé et renvoie l'identité associée (utilisé à la connexion)."""
    return user
