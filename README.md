# Happy New Year 2027 Surprise
Express + SQLite + bcrypt sessions. Public page `/`, admin `/admin`.
## Run locally
    npm install
    cp .env.example .env        # set SESSION_SECRET
    npm run create-admin -- veerendra 'a-long-password'
    npm start                   # http://localhost:3000  (admin: /admin)
## Deploy (needs a Node host with a persistent disk, e.g. Render/Railway/Fly.io)
Build: `npm install` · Start: `npm start` · Env: `NODE_ENV=production`, `SESSION_SECRET`, `DATA_DIR=/data` (mount a persistent disk there; it holds the DB and uploads). Run `npm run create-admin -- user pass` once in the host shell. Add a custom domain in the host's dashboard. Then paste the live URL in Admin > Website settings: the QR code is generated from it. Update by pushing to git.
## Background & button customization (Admin)
- **Background image**: upload JPG/PNG/WebP (uploading replaces the old file; *Delete* removes it from disk), or pick a preset (Hearts, Polka dots, Stars, Bokeh). Tune opacity, blur, brightness, position and size (`cover`, `contain`, `auto`, or a tile size like `90px`).
- **Buttons**: 8 designs (Romantic Pink, Heart Glow, Glass, Gradient Pink, Luxury Gold, Neon Glow, Minimal White, Transparent Outline) plus colour, text colour, size, radius, shadow and hover animation (lift/pulse/glow/none). Blank colours use the design's own.
- **Preview**: the header shows "Unsaved changes" vs "All saved". *Save* persists; *Preview draft* shows unsaved edits in the preview without a reload; tick *Instant preview* to push every change live; *Saved version* reloads what is stored.
## Security headers, CSP and reverse proxies
- **Content-Security-Policy**: every HTML response gets a per-request nonce policy (`script-src`/`style-src 'nonce-…'`, no `unsafe-inline`, no `unsafe-eval`, `default-src 'none'`, `object-src 'none'`, `frame-ancestors 'self'`). The pages contain no inline event handlers or `style=` attributes; admin controls use delegated `data-click/data-input/data-change` listeners. Only Google Fonts (CSS + font files) is allowed cross-origin. If you add a script, put it in a `<script>` tag (it receives the nonce automatically) – never use `onclick=`/`style=` attributes.
- **TRUST_PROXY**: unset by default (client IP = socket address, so `X-Forwarded-For` cannot be spoofed to dodge login rate limiting). Behind exactly one HTTPS proxy (Render, Railway, Fly.io, Heroku…) set `TRUST_PROXY=1`; for other layouts use the hop count, `loopback`, or a CIDR list. `true`/`*` are refused at startup. In production, secure cookies need the proxy to be trusted, so unset `TRUST_PROXY` behind a proxy will break login (a warning is logged).
- HSTS is sent when `NODE_ENV=production`. Run the whole suite with `python3 qa-test.py` (needs Playwright + Chromium; it starts its own server and database).
