/* ============================================================================
   Horizon — pont de synchronisation côté client (phase 1)
   ----------------------------------------------------------------------------
   À inclure dans carnetdevoyage.html APRÈS le script existant. Il enveloppe la
   logique localStorage déjà présente : on garde l'offline-first, on ajoute la
   sauvegarde cloud + le multi-appareils sans réécrire l'app.

   Hypothèses : l'app expose `state`, `save()` et `load()` au scope global
   (c'est le cas dans le fichier actuel).
   ========================================================================== */
(function () {
  const API = "http://localhost:8000/api/v1";
  const TOK = "horizon_tokens";

  const tokens = () => JSON.parse(localStorage.getItem(TOK) || "null");
  const setTokens = (t) => localStorage.setItem(TOK, JSON.stringify(t));

  async function api(path, { method = "GET", body, auth = true, retry = true } = {}) {
    const headers = { "Content-Type": "application/json" };
    const t = tokens();
    if (auth && t) headers.Authorization = "Bearer " + t.access_token;
    const res = await fetch(API + path, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
    });
    // Access expiré → on tente un refresh une fois.
    if (res.status === 401 && auth && retry && t?.refresh_token) {
      const r = await fetch(API + "/auth/refresh", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: t.refresh_token }),
      });
      if (r.ok) {
        setTokens(await r.json());
        return api(path, { method, body, auth, retry: false });
      }
    }
    return res;
  }

  // --- Auth (à brancher sur un écran de connexion minimal) ---
  window.horizonAuth = {
    register: async (email, password) =>
      setTokens(await (await api("/auth/register", { method: "POST", auth: false, body: { email, password } })).json()),
    login: async (email, password) =>
      setTokens(await (await api("/auth/login", { method: "POST", auth: false, body: { email, password } })).json()),
    logout: () => localStorage.removeItem(TOK),
    isLoggedIn: () => !!tokens(),
  };

  // --- Pull au démarrage : l'état serveur prime s'il est plus récent ---
  let revision = Number(localStorage.getItem("horizon_revision") || 0);
  window.horizonPull = async function () {
    if (!tokens()) return;
    const res = await api("/state");
    if (!res.ok) return;
    const { revision: rev, state: remote } = await res.json();
    if (rev > revision && remote && (remote.trips || remote.visited)) {
      window.state = remote;
      revision = rev;
      localStorage.setItem("horizon_revision", String(rev));
      localStorage.setItem("horizon_carnet_v1", JSON.stringify(remote));
      if (window.render) window.render();
    }
  };

  // --- Push (debounce) : appelé après chaque save() local ---
  let timer = null;
  async function push() {
    if (!tokens()) return;
    const res = await api("/state", {
      method: "PUT",
      body: { base_revision: revision, state: window.state },
    });
    if (res.ok) {
      const { revision: rev } = await res.json();
      revision = rev;
      localStorage.setItem("horizon_revision", String(rev));
    } else if (res.status === 409) {
      // Conflit : un autre appareil a écrit. Stratégie simple : le serveur gagne.
      // (En phase 2, fusion fine par entité via /sync.)
      const { detail } = await res.json();
      window.state = detail.state;
      revision = detail.revision;
      localStorage.setItem("horizon_revision", String(revision));
      localStorage.setItem("horizon_carnet_v1", JSON.stringify(window.state));
      if (window.render) window.render();
    }
  }
  function schedulePush() {
    clearTimeout(timer);
    timer = setTimeout(push, 1200);
  }

  // On enveloppe save() pour déclencher la synchro après chaque écriture locale.
  const originalSave = window.save;
  window.save = function () {
    originalSave.apply(this, arguments);
    schedulePush();
  };

  // --- Upload photo : remplace le stockage base64 par une URL serveur ---
  // À appeler dans resizeImage()/handleLogPhotos() à la place du dataURL.
  window.horizonUploadPhoto = async function (blob, ext = "jpg") {
    const pre = await (await api("/media/presign", { method: "POST", body: { content_type: blob.type || "image/jpeg", ext } })).json();
    await fetch(pre.upload_url, { method: "PUT", headers: { Authorization: "Bearer " + tokens().access_token, "Content-Type": blob.type }, body: blob });
    return pre.public_url; // à stocker dans entry.photos au lieu du base64
  };

  // Synchro initiale au chargement.
  window.addEventListener("load", () => window.horizonPull());
})();
