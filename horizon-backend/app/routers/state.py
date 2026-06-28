"""Sync « document » (phase 1).

GET  /state  → état complet + révision courante.
PUT  /state  → enregistre si base_revision == révision serveur, sinon 409 +
               état serveur (le client fusionne et re-tente).

C'est la couche de sauvegarde/multi-appareils la plus rapide à brancher sur le
front : remplacer save()/load() par un appel à ces endpoints (cf. README §3).
"""
import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import User, UserState
from ..schemas import StateIn, StateOut

router = APIRouter(prefix="/state", tags=["sync"])


def _get_or_create(db: Session, user: User) -> UserState:
    st = db.get(UserState, user.id)
    if st is None:
        st = UserState(user_id=user.id, revision=0, data="{}")
        db.add(st)
        db.commit()
        db.refresh(st)
    return st


@router.get("", response_model=StateOut)
def get_state(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> StateOut:
    st = _get_or_create(db, user)
    return StateOut(revision=st.revision, state=json.loads(st.data or "{}"))


@router.put("", response_model=StateOut)
def put_state(
    body: StateIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StateOut:
    st = _get_or_create(db, user)
    if body.base_revision != st.revision:
        # Conflit : un autre appareil a écrit entre-temps. On renvoie l'état
        # serveur pour que le client fusionne (HTTP 409).
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            detail={
                "message": "Révision périmée — récupérez l'état serveur et refusionnez.",
                "revision": st.revision,
                "state": json.loads(st.data or "{}"),
            },
        )
    st.data = json.dumps(body.state, ensure_ascii=False)
    st.revision += 1
    db.commit()
    db.refresh(st)
    return StateOut(revision=st.revision, state=body.state)
