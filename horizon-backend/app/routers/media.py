"""Upload de photos — presign + stockage.

Objectif : sortir les photos du base64 (localStorage saturé) vers un stockage
objet. Le client demande une URL d'upload, puis PUT l'image directement dessus.

- media_backend == "s3" : génère une URL signée S3/R2/MinIO (upload direct,
  le serveur ne relaie pas les octets).
- media_backend == "local" (défaut, dev) : l'upload passe par PUT /media/{key}.
"""
import datetime as dt
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse

from ..config import settings
from ..deps import get_current_user
from ..models import User
from ..schemas import PresignIn, PresignOut

router = APIRouter(prefix="/media", tags=["media"])


@router.post("/presign", response_model=PresignOut)
def presign(body: PresignIn, user: User = Depends(get_current_user)) -> PresignOut:
    today = dt.date.today().isoformat()
    key = f"u{user.id}/{today}/{uuid.uuid4().hex}.{body.ext.lstrip('.')}"

    if settings.media_backend == "s3":
        # En prod : générer une URL signée avec boto3.
        #   import boto3
        #   s3 = boto3.client("s3", region_name=settings.s3_region,
        #                     endpoint_url=settings.s3_endpoint_url or None)
        #   upload_url = s3.generate_presigned_url(
        #       "put_object",
        #       Params={"Bucket": settings.s3_bucket, "Key": key,
        #               "ContentType": body.content_type},
        #       ExpiresIn=900)
        #   public_url = f"{settings.media_public_base_url}/{key}"
        raise HTTPException(
            status.HTTP_501_NOT_IMPLEMENTED,
            "Backend S3 : décommenter l'intégration boto3 et configurer s3_*.",
        )

    # Backend local (dev) : upload en PUT sur l'API, lecture via /media statique.
    return PresignOut(
        upload_url=f"{settings.api_base_url}/media/{key}",
        key=key,
        public_url=f"{settings.media_public_base_url}/{key}",
        method="PUT",
    )


@router.put("/{key:path}")
async def upload_local(key: str, request: Request, user: User = Depends(get_current_user)):
    """Réception d'un upload (backend local uniquement)."""
    if settings.media_backend != "local":
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Upload local désactivé")
    import os

    safe = os.path.normpath(key).lstrip("/")
    if ".." in safe.split(os.sep):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Clé invalide")
    dest = os.path.join(settings.media_local_dir, safe)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "wb") as fh:
        fh.write(await request.body())
    return JSONResponse({"ok": True, "url": f"{settings.media_public_base_url}/{key}"})
