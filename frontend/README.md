# frontend

Vue 3 single-page app for **Survive or Die**: lists the games, renders each game's form from
its schema, shows the prediction, and keeps a history for logged-in users.

It only talks to the Spring backend, always on the **same origin**. Paths that belong to the
backend (`/api`, `/oauth2`, `/login`, `/logout`) are forwarded by Vite in development and by
nginx in the container, so there is no CORS and the `SESSION` cookie just works.

Stack: Vue 3, Vite, vue-router (history mode), Pinia, axios, Tailwind CSS. Plain JavaScript.

## Layout

```
src/
  api.js              every backend call + the CSRF header (one place)
  stores/auth.js      logged in or guest (GET /api/me), login / logout / delete account
  router/index.js     /  ·  /games/:id  ·  /me/results  ·  catch-all "not found"
  views/              one component per page
  components/GameField.vue   one form input, chosen by the field's kind (number / category / boolean)
  gameThemes.js       optional look per game: pictures and font (see below)
nginx/app.conf        nginx config for the container (SPA routing, caching, reverse proxy)
Containerfile         multi-stage build on Red Hat UBI images
```

Nothing is hardcoded per game: titles, fields, outcomes and metrics all come from the backend.

## Local development (Vite)

Needs Node.js 22.18+ and the backend reachable on `http://localhost:8080` (the compose stack,
or the backend started from the IDE).

```sh
npm install
npm run dev        # http://localhost:5173
```

No Node on the machine? Run the same commands in the UBI Node image (`--network host` lets
Vite reach `localhost:8080` and lets your browser reach `localhost:5173`):

```sh
podman run --rm -it --network host --user 0 --security-opt label=disable \
  -v "$PWD":/app -w /app registry.access.redhat.com/ubi9/nodejs-22 \
  sh -c 'npm install && npm run dev'
```

**Google login in dev:** the Vite proxy keeps the browser's `Host` header (`changeOrigin: false`),
so the backend builds the OAuth redirect URI for the dev server. Add this extra
**Authorized redirect URI** to the Google OAuth client:

```
http://localhost:5173/login/oauth2/code/google
```

With the compose stack running, `localhost:8080` is the nginx container, which forwards to the
backend and also passes the `Host` header through, so this still works.

## Container

```sh
podman build -t mini-games-frontend:dev frontend/    # from the repo root
podman compose up -d                                  # http://localhost:8080
```

- **Build stage** `registry.access.redhat.com/ubi9/nodejs-22`: `npm ci`, `npm run build`.
- **Runtime stage** `registry.access.redhat.com/ubi9/nginx-126`: only `dist/` is copied in.
  Runs as the image's non-root user (1001) and listens on 8080.
- `nginx/app.conf` goes into `/opt/app-root/etc/nginx.default.d/`, which the image includes
  inside its default server block, so the image's own `nginx.conf` is left untouched. It:
  - answers `index.html` for client-side routes (`try_files $uri $uri/ /index.html`), so deep
    links like `/games/hogwarts` work;
  - proxies `/api/`, `/oauth2/`, `/login`, `/logout` to `http://backend:8080` with the original
    `Host` header (Spring builds Google's redirect URI from it) plus `X-Forwarded-For` / `-Proto`;
  - caches `/assets/*` for a year (Vite puts a content hash in those names) and serves
    `index.html` with `Cache-Control: no-cache`, so a new deploy is picked up immediately.
- nginx logs go to stdout/stderr: `podman logs survive-or-die_frontend_1`.

In `compose.yaml` the frontend publishes `127.0.0.1:8080`; the backend has no published port
and is only reachable through nginx.

nginx resolves `backend` once, at startup. If you recreate only the backend container, restart
the frontend too (`podman compose restart frontend`).

## Game themes (images, font)

All optional; games and questions without one get a plain card and the app's font.
Configured in `src/gameThemes.js`.

**Font**: `font` in a game's entry is a `font-*` class from `src/assets/main.css`, applied to its card in the list and to
the whole game page (e.g. Titanic uses `font-petit-formal`). Load the font itself in `index.html`.
Everything without a game font uses the app's default font, Mystery Quest (`--font-sans` in `main.css`).

**Colour palette**: `palette` is a `palette-*` class from `src/assets/main.css` that recolours the
whole game page (text, inputs, button, focus ring, probability bars), e.g. Spaceship Titanic uses
`palette-lime` (lime-400). Add a palette by copying `palette-lime` and changing the colour.

**Game background**: shown behind the game's card in the list and as the full-window backdrop
of its page (darkened so the text stays readable). Two ways to add one:

- by file name, no code change: `src/assets/games/<game id>.jpg` (also .jpeg, .png, .webp, .avif).
  Bundled by Vite with hashed names, so cached like the other assets.
- listed by hand: put the file in `public/<game id>/` (any name) and set `background` in the
  `themes` table, e.g. `public/titanic/titanic_bg.png`.

**Question pictures**: a picture behind one question's card, set per field in the same table
(`fields: { <field name from the game's schema>: '/<game id>/<file>' }`), e.g. the Titanic
"Ticket class" field (`Pclass`) uses `public/titanic/titanic_ticket.avif`.

**Title and result pictures**: `header` (the card with the game's title) and `result` (the card
that shows the prediction) in the same table, e.g. Titanic uses `titanic.jpg` and `titanic_fate.webp`.

**Home page background**: `public/random_bg.png`, the full-window backdrop of the games list
(set in `src/views/GameListView.vue`). Replace the file to change it.

Rebuild the container image after adding images.
