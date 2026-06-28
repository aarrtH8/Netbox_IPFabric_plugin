"""Clés d'accès (auth sans mot de passe).

Le client envoie sa clé en `Authorization: Bearer <clé>`. Le serveur ne stocke
que le SHA-256 de la clé (jamais la clé en clair). HTTPS est indispensable en
production pour protéger la clé en transit (cf. README : Cloudflare Tunnel /
reverse proxy Synology).
"""
import hashlib
import secrets


def hash_key(key: str) -> str:
    return hashlib.sha256(key.strip().encode()).hexdigest()


def generate_key() -> str:
    """Clé lisible et copiable (~32 caractères URL-safe)."""
    return secrets.token_urlsafe(24)
