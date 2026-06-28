"""Modèles SQLAlchemy.

- `User` / `UserState` portent la **phase 1** (sync « document ») : tout l'état
  de l'app est stocké en JSON, versionné par `revision`.
- Les tables relationnelles (`Trip`, `Hotel`, ...) sont la cible **phase 2**
  (sync granulaire, partage, co-édition). Elles reprennent fidèlement le modèle
  du front (les `id` sont les `uid()` générés côté client).
"""
from __future__ import annotations

import datetime as dt

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def _now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


# ----------------------------------------------------------------------------
# Comptes
# ----------------------------------------------------------------------------
class User(Base):
    """Identité = une clé d'accès (pas d'e-mail ni de mot de passe)."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    # SHA-256 de la clé d'accès (la clé en clair n'est jamais stockée).
    key_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    label: Mapped[str] = mapped_column(String(80), default="carnet")
    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    state: Mapped["UserState"] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")


class UserState(Base):
    """Phase 1 — état complet de l'app (le `state` JSON du front)."""
    __tablename__ = "user_states"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    revision: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    # JSON portable (Text) pour rester compatible SQLite ET PostgreSQL.
    # En prod Postgres, on peut basculer en JSONB pour requêter le contenu.
    data: Mapped[str] = mapped_column(Text, default="{}")
    updated_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), default=_now, onupdate=_now
    )

    user: Mapped[User] = relationship(back_populates="state")


# ----------------------------------------------------------------------------
# Phase 2 — modèle relationnel (sync granulaire / partage)
# Chaque entité porte `updated_at` + `deleted_at` (soft-delete pour la synchro).
# Les clés primaires sont les identifiants client (`uid()`), d'où String.
# ----------------------------------------------------------------------------
class _Syncable:
    updated_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), default=_now, onupdate=_now, nullable=False
    )
    deleted_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class VisitedPlace(Base, _Syncable):
    __tablename__ = "visited_places"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    country: Mapped[str] = mapped_column(String(120))
    city: Mapped[str | None] = mapped_column(String(120))
    lat: Mapped[float | None] = mapped_column(Float)
    lng: Mapped[float | None] = mapped_column(Float)
    radius: Mapped[float] = mapped_column(Float, default=0)


class Trip(Base, _Syncable):
    __tablename__ = "trips"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(200))
    start_date: Mapped[dt.date | None] = mapped_column(Date)
    end_date: Mapped[dt.date | None] = mapped_column(Date)
    image_url: Mapped[str | None] = mapped_column(Text)
    with_dog: Mapped[bool] = mapped_column(Boolean, default=False)
    packing_initialized: Mapped[bool] = mapped_column(Boolean, default=False)
    position: Mapped[int] = mapped_column(Integer, default=0)

    steps: Mapped[list["TripStep"]] = relationship(cascade="all, delete-orphan")
    hotels: Mapped[list["Hotel"]] = relationship(cascade="all, delete-orphan")
    excursions: Mapped[list["Excursion"]] = relationship(cascade="all, delete-orphan")
    packing_items: Mapped[list["PackingItem"]] = relationship(cascade="all, delete-orphan")
    log_entries: Mapped[list["LogEntry"]] = relationship(cascade="all, delete-orphan")


class TripStep(Base, _Syncable):
    __tablename__ = "trip_steps"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    trip_id: Mapped[str] = mapped_column(ForeignKey("trips.id", ondelete="CASCADE"), index=True)
    label: Mapped[str] = mapped_column(String(200))
    position: Mapped[int] = mapped_column(Integer, default=0)


class Hotel(Base, _Syncable):
    __tablename__ = "hotels"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    trip_id: Mapped[str] = mapped_column(ForeignKey("trips.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(200))
    arrival: Mapped[dt.date | None] = mapped_column(Date)
    departure: Mapped[dt.date | None] = mapped_column(Date)
    checkin: Mapped[str | None] = mapped_column(String(10))
    checkout: Mapped[str | None] = mapped_column(String(10))
    address: Mapped[str | None] = mapped_column(Text)
    phone: Mapped[str | None] = mapped_column(String(40))
    reservation: Mapped[str | None] = mapped_column(String(120))


class Excursion(Base, _Syncable):
    __tablename__ = "excursions"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    trip_id: Mapped[str] = mapped_column(ForeignKey("trips.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(200))
    type: Mapped[str] = mapped_column(String(20), default="planning")  # planning | idea
    step_id: Mapped[str | None] = mapped_column(String(32))
    price: Mapped[float] = mapped_column(Float, default=0)
    date: Mapped[dt.date | None] = mapped_column(Date)
    from_hotel_id: Mapped[str | None] = mapped_column(String(32))
    travel_time: Mapped[str | None] = mapped_column(String(80))
    info: Mapped[str | None] = mapped_column(Text)


class PackingItem(Base, _Syncable):
    __tablename__ = "packing_items"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    trip_id: Mapped[str] = mapped_column(ForeignKey("trips.id", ondelete="CASCADE"), index=True)
    category: Mapped[str] = mapped_column(String(80))
    label: Mapped[str] = mapped_column(String(200))
    checked: Mapped[bool] = mapped_column(Boolean, default=False)


class LogEntry(Base, _Syncable):
    __tablename__ = "log_entries"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    trip_id: Mapped[str] = mapped_column(ForeignKey("trips.id", ondelete="CASCADE"), index=True)
    date: Mapped[dt.date | None] = mapped_column(Date)
    title: Mapped[str | None] = mapped_column(String(200))
    text: Mapped[str | None] = mapped_column(Text)
    # excursionIds : liste d'ID (N–N simplifié en JSON-texte pour le scaffold).
    excursion_ids: Mapped[str] = mapped_column(Text, default="[]")

    photos: Mapped[list["LogPhoto"]] = relationship(cascade="all, delete-orphan")


class LogPhoto(Base, _Syncable):
    __tablename__ = "log_photos"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    log_entry_id: Mapped[str] = mapped_column(ForeignKey("log_entries.id", ondelete="CASCADE"), index=True)
    url: Mapped[str] = mapped_column(Text)          # URL stockage objet (plus de base64)
    storage_key: Mapped[str | None] = mapped_column(Text)


class ShareLink(Base):
    """Lien public lecture seule vers un carnet (phase 2)."""
    __tablename__ = "share_links"

    token: Mapped[str] = mapped_column(String(64), primary_key=True)
    trip_id: Mapped[str] = mapped_column(ForeignKey("trips.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=_now)
