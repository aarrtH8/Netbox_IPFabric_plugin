# Horizon — Proposition de back-end

Proposition d'architecture serveur pour l'application **Horizon · Carnet de voyage**
(le fichier `carnetdevoyage.html`). Ce document décrit *pourquoi* un back-end,
*quoi* construire et *comment*, accompagné d'un squelette FastAPI exécutable
dans `app/`.

---

## 1. Le front aujourd'hui

L'app est une PWA mobile-first en un seul fichier HTML/JS (vanilla, Leaflet).
Elle est **100 % hors-ligne** : tout l'état est sérialisé en JSON dans
`localStorage` sous la clé `horizon_carnet_v1`.

```js
// État global (cf. carnetdevoyage.html)
state = {
  visited: [ { id, country, city, lat, lng, radius } ],   // « carte de vie »
  trips:   [ {
    id, name, startDate, endDate, imageUrl, withDog,
    steps:       [ { id, label } ],
    hotels:      [ { id, name, arrival, departure, checkin, checkout,
                     address, phone, reservation } ],
    excursions:  [ { id, name, type, stepId, price, date,
                     fromHotelId, travelTime, info } ],
    packing:     { initialized, items: [ { id, category, label, checked } ] },
    logbook:     [ { id, date, title, text, excursionIds, photos:[base64] } ]
  } ]
}
```

### Limites qui justifient un back-end

| Problème | Conséquence aujourd'hui |
|---|---|
| Pas de compte / pas de cloud | Données liées à **un** navigateur. Cache vidé = tout perdu. |
| Photos en **base64** dans `localStorage` | Quota ~5 Mo vite atteint → `save()` échoue (« stockage plein »). |
| Aucune synchro | Impossible de continuer son carnet sur un autre appareil (tél. ↔ ordi). |
| Partage limité | Le partage se fait par export d'un fichier HTML, pas par lien. |
| Pas de collaboration | Un couple ne peut pas co-éditer le même voyage. |

**Principe directeur : ne pas sacrifier l'offline-first.** Le back-end vient
*compléter* `localStorage` (sauvegarde + synchro + partage), il ne le remplace
pas. L'app doit rester utilisable dans l'avion, sans réseau.

---

## 2. Pile technique recommandée

| Couche | Choix | Pourquoi |
|---|---|---|
| API | **Python 3.11 + FastAPI** | Async, typage Pydantic, OpenAPI auto, démarrage rapide. Aligné avec l'écosystème Python du dépôt. |
| Base de données | **PostgreSQL 15** | Relationnel adapté (voyages → hôtels/excursions…), `JSONB` pour la souplesse, robuste. |
| ORM / migrations | **SQLAlchemy 2 + Alembic** | Standard, async-ready, migrations versionnées. |
| Auth | **Clé d'accès pré-partagée** (sans mot de passe) | Aucun compte ni e-mail à gérer. La clé EST le credential (`Authorization: Bearer <clé>`). Idéal pour un NAS familial. Même clé sur 2 appareils = même carnet. |
| Stockage photos | **Objet S3-compatible** (AWS S3, Cloudflare R2, MinIO) | Sort les photos de la base et du `localStorage`. URLs signées. |
| Cache / files | **Redis** (optionnel, phase 2) | Rate-limiting, files d'envoi d'e-mails. |
| Déploiement | **Docker + docker-compose** → Fly.io / Railway / VPS | Reproductible ; `docker-compose.yml` fourni. |

> **Alternative Node.js** : Fastify + Prisma + PostgreSQL donne une pile
> équivalente si l'équipe préfère JS de bout en bout. Le modèle de données et
> l'API ci-dessous sont identiques.

---

## 3. Stratégie de synchronisation (le cœur du sujet)

L'app génère déjà des **identifiants côté client** (`uid()`), ce qui facilite
énormément une synchro offline-first. Deux approches, livrées en deux phases.

### Phase 1 — Sync « document » (MVP, change minimal au front)

On stocke l'état complet de l'utilisateur tel quel, plus un numéro de révision.

- `GET  /api/v1/state` → `{ revision, state }`
- `PUT  /api/v1/state` avec `{ baseRevision, state }`
  - si `baseRevision == revision_serveur` → on enregistre, `revision++`
  - sinon → **409 Conflict** + l'état serveur (le client fusionne / re-tente)

Côté front, il suffit de remplacer `save()`/`load()` par un wrapper qui écrit
dans `localStorage` **puis** pousse au serveur (debounce), et qui « pull » au
démarrage. C'est ~50 lignes de JS. Les photos, elles, partent vers le stockage
objet (cf. §5) et l'état ne contient plus que des **URLs**, pas du base64.

✅ Rapide à livrer, peu de risque. ❌ Granularité grossière (tout l'état), pas de
co-édition fine.

### Phase 2 — Sync granulaire par entité (last-write-wins + tombstones)

Chaque entité (voyage, hôtel, excursion, item, entrée) porte `updated_at` et un
flag de suppression logique (`deleted_at`). Endpoint de synchro delta :

- `POST /api/v1/sync` avec `{ since: <timestamp>, changes: [...] }`
  → applique les changements entrants (LWW sur `updated_at`), renvoie les
  changements serveur depuis `since`.

Permet la **co-édition** (un couple sur le même voyage) et réduit la bande
passante. Les ID client (`uid()`) servent de clés primaires → pas de
réconciliation d'ID. C'est la cible, mais on commence par la phase 1.

---

## 4. Modèle de données relationnel

```
users ─┬─< visited_places
       └─< trips ─┬─< trip_steps
                  ├─< hotels
                  ├─< excursions  (→ step_id, → from_hotel_id)
                  ├─< packing_items
                  └─< log_entries ─┬─< log_photos
                                   └─< log_entry_excursions (N–N)
trips ─< trip_members  (collaboration, phase 2)
share_links (token public → trip, lecture seule)
```

Chaque table « contenu » porte `id` (= `uid()` client, texte), `updated_at`,
`deleted_at` (soft-delete pour la synchro). Le détail SQLAlchemy est dans
`app/models.py`.

---

## 5. Photos — sortir du base64

Flux recommandé (upload direct, le serveur ne relaie pas les octets) :

1. Le client demande une URL signée : `POST /api/v1/media/presign`
   `{ contentType, ext }` → `{ uploadUrl, key, publicUrl }`.
2. Le client `PUT` l'image **directement** sur le stockage objet.
   Il continue à **redimensionner/compresser** côté client comme aujourd'hui
   (`resizeImage()`), ce qui économise la bande passante.
3. L'entrée de carnet ne stocke plus que `publicUrl` au lieu du base64.

Bénéfices : `localStorage` ne sature plus, les carnets partagés affichent de
vraies images, et la base reste légère.

---

## 6. API REST (v1) — vue d'ensemble

Toutes les routes (sauf `/health` et le partage public) attendent l'en-tête
`Authorization: Bearer <clé d'accès>`.

| Méthode | Route | Rôle |
|---|---|---|
| `GET`  | `/auth/me` | Valide la clé, renvoie l'identité du carnet |
| `GET`  | `/state` | État complet (sync phase 1) |
| `PUT`  | `/state` | Remplace l'état (concurrence optimiste, 409 si conflit) |
| `POST` | `/sync` | Sync delta (phase 2) |
| `GET/POST/PATCH/DELETE` | `/trips`, `/trips/{id}` | CRUD granulaire (phase 2) |
| `POST` | `/media/presign` | URL d'upload pour une photo |
| `PUT`  | `/media/{key}` | Réception de l'upload (backend local/NAS) |
| `POST` | `/trips/{id}/share` | Crée un lien public lecture seule (phase 2) |
| `GET`  | `/share/{token}` | Rendu public d'un carnet, sans clé (phase 2) |

OpenAPI complet auto-généré sur `/docs` une fois le serveur lancé.

---

## 7. Sécurité

- **Clé d'accès** : longue, aléatoire (`secrets.token_urlsafe`), stockée côté
  serveur uniquement en **SHA-256** (jamais en clair). Le client l'envoie en
  `Authorization: Bearer <clé>`.
- **HTTPS obligatoire** en production : la clé transite à chaque requête — elle
  doit être chiffrée en transit (Cloudflare Tunnel ou reverse proxy Synology
  avec Let's Encrypt, cf. §10). En clair sur HTTP = clé exposée.
- Autorisation : chaque requête est filtrée par `user_id` (une clé ne voit que
  son carnet).
- Pour révoquer un appareil perdu : changer la clé (`ACCESS_KEYS`) → l'ancienne
  ne fonctionne plus.
- CORS restreint à l'origine de l'app.
- Validation stricte (Pydantic) : bornes sur `radius`, `price`, longueurs.
- Proxy géocodage : router Nominatim côté serveur évite d'exposer l'IP du
  client et permet de respecter la politique d'usage (cache + User-Agent).
- Stockage objet privé + URLs signées à expiration pour les photos privées ;
  bucket public uniquement pour les carnets explicitement partagés.

---

## 8. Feuille de route

- **Phase 1 (MVP — ✅ livré dans ce dossier)** : auth par clé d'accès,
  `GET/PUT /state`, presign + upload photos, et **intégration côté front déjà
  faite** dans `frontend/carnetdevoyage.html`. → sauvegarde + multi-appareils.
- **Phase 2 (~2–3 sem.)** : Modèle relationnel, `/sync` delta, liens de
  partage publics, co-édition (trip_members).
- **Phase 3** : météo réelle (proxy + cache), notifications PWA (rappels
  check-in / « remplis ton carnet ce soir »), export PDF serveur, recherche.

---

## 9. Lancer le squelette

```bash
cd horizon-backend
cp .env.example .env            # définir ACCESS_KEYS (ou laisser vide)
docker compose up --build       # API + PostgreSQL
# → http://localhost:8000/docs  (Swagger)
```

Sans Docker (SQLite, zéro install BDD) :

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
# Au 1er démarrage sans ACCESS_KEYS, une clé est générée et affichée dans la
# console (et écrite dans ./access_key.txt). Collez-la dans l'app (bouton ☁️).
```

**Connecter l'app** : ouvrir `frontend/carnetdevoyage.html`, toucher le bouton
**☁️** (en-tête), saisir l'adresse de l'API (`http://localhost:8000/api/v1` en
local) et la clé d'accès. C'est tout — la synchro démarre.

Le squelette implémente **la phase 1 complète** (auth par clé d'accès,
`GET/PUT /state` avec concurrence optimiste, upload de photos en stockage
local/NAS) et fournit les **modèles relationnels** prêts pour la phase 2.
Voir `app/`, `app/routers/` et `frontend/carnetdevoyage.html`.

---

## 10. Auto-hébergement sur NAS (Synology / QNAP / TrueNAS…)

Héberger chez soi sur un NAS **simplifie** l'architecture proposée — et le NAS,
toujours allumé, est un excellent hôte pour ce type d'app familiale.

### Ce qui se simplifie

| Composant cloud | Équivalent NAS |
|---|---|
| Stockage objet S3/R2 | **Dossier partagé du NAS** (`MEDIA_BACKEND=local` → volume Docker). Inutile de payer un bucket. |
| PostgreSQL managé | **SQLite** (un seul fichier sur le disque du NAS) suffit pour un usage perso/familial. Postgres reste possible via un 2ᵉ conteneur. |
| Load-balancer / autoscale | Inutile : un conteneur unique. |

→ Pour ce cas, utiliser **`docker-compose.nas.yml`** (un seul service, SQLite,
photos sur un dossier du NAS).

### Pas à pas Synology (Container Manager / DSM 7)

1. **Activer Docker** : Centre de paquets → installer **Container Manager**.
2. **Copier le projet** : déposer le dossier `horizon-backend/` dans un dossier
   partagé, ex. `/volume1/docker/horizon/` (File Station).
3. **Créer le projet** : Container Manager → *Projet* → *Créer* → chemin =
   `/volume1/docker/horizon`, fichier compose = `docker-compose.nas.yml`.
4. **Clé d'accès** : soit définir `ACCESS_KEYS` dans le compose (une clé longue
   de votre choix), soit laisser vide → une clé est générée et écrite dans
   `/volume1/docker/horizon/data/access_key.txt`. Récupérez-la dans File Station.
5. **Lancer**. L'API écoute sur le port `8000` du NAS.
6. **Synchroniser l'app** : ouvrir `carnetdevoyage.html`, bouton **☁️**, saisir
   `https://<votre-domaine>/api/v1` + la clé. Idem sur le téléphone (même clé).

En ligne de commande (SSH) c'est l'équivalent de :

```bash
cd /volume1/docker/horizon
# clé fournie :
ACCESS_KEYS="une-cle-longue-et-secrete" docker compose -f docker-compose.nas.yml up -d
# …ou clé auto-générée : lancer sans ACCESS_KEYS puis lire data/access_key.txt
```

Ajuster le montage `/volume1/docker/horizon/...` au chemin réel de ton NAS.

### Le vrai sujet : accès depuis l'extérieur + HTTPS

L'app a besoin de **HTTPS** (contexte sécurisé requis par la PWA, la
géolocalisation, l'appareil photo, et pour chiffrer la clé d'accès en transit).
Trois options, de la plus simple à la plus « réseau » :

1. **Cloudflare Tunnel** *(recommandé)* — un conteneur `cloudflared` expose
   l'API en `https://carnet.tondomaine.fr` **sans ouvrir de port** sur ta box,
   sans IP fixe, et masque ton IP maison. HTTPS géré par Cloudflare.
2. **Reverse proxy du NAS + DDNS** — Synology/QNAP ont un reverse proxy intégré
   et Let's Encrypt en un clic ; nécessite d'ouvrir le port 443 et un DDNS
   (QuickConnect/DDNS) si l'IP est dynamique.
3. **VPN (Tailscale / WireGuard)** — si seuls les appareils de la famille
   accèdent au carnet : aucune exposition publique, le plus privé. Tailscale
   s'installe en paquet sur la plupart des NAS.

> Après avoir choisi l'URL publique, mettre à jour `CORS_ORIGINS`,
> `MEDIA_PUBLIC_BASE_URL` et `API_BASE_URL` avec ce domaine (en `https://`).

### Sauvegardes (important)

Le RAID n'est **pas** une sauvegarde. Planifier :
- une copie régulière du fichier `horizon.db` (SQLite) et du dossier `media/`
  vers un autre support (Hyper Backup Synology, `rsync`, disque externe) ;
- règle 3-2-1 : 3 copies, 2 supports, 1 hors site (ex. chiffré vers un cloud).

### Note matériel (NAS ARM)

Beaucoup de NAS sont en ARM64. L'image `python:3.11-slim` est multi-arch et
`psycopg2-binary` fournit des wheels ARM → rien à compiler. Si tu restes en
SQLite, aucune dépendance native n'est même nécessaire.
