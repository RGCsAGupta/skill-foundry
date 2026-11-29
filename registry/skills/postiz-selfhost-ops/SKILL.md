---
name: postiz-selfhost-ops
description: >-
  Deploys and operates self-hosted Postiz v2.12+ (Docker Compose with Temporal, PostgreSQL, and Redis behind Cloudflare Tunnel), configures Meta Developer Apps and Instagram Professional OAuth, and drives Postiz via Public API v1 and MCP with human-approval draft gates. Use when standing up Postiz, wiring Instagram Business/Creator publishing, or automating social drafts safely. Do not use for Postiz Cloud billing or non-Postiz schedulers.
license: MIT
metadata:
  version: "1.0.0"
  tags: [postiz, self-host, docker-compose, temporal, cloudflare-tunnel, instagram, meta-graph-api, mcp, public-api]
---

# Postiz Self-Host & Instagram Operations

Run a zero-open-port Postiz v2.12+ stack behind Cloudflare Tunnel, connect Instagram Professional accounts via Meta OAuth, and stage AI/API posts behind mandatory human-approval draft gates.

## 1. Self-Host Postiz v2.12+ Behind Cloudflare Tunnel

1. **Clone Canonical Stack:**
   - Clone `https://github.com/gitroomhq/postiz-docker-compose` (v2.12+ requires Temporal + `dynamicconfig/`, `temporal-postgresql`, `temporal-elasticsearch`, `postiz-postgres`, `postiz-redis`, and `postiz` on port `4007:5000`).
   - If upgrading from `<= v2.11.2`, migrate PostgreSQL volume data into the Temporal compose stack rather than bumping the image tag alone.
2. **Pin Core Environment Variables:**
   - Set `MAIN_URL`, `FRONTEND_URL` (`https://<host>`), and `NEXT_PUBLIC_BACKEND_URL` (`https://<host>/api`) to the **exact same `https://` parent domain** so `Secure; SameSite=None` cookies and OAuth state round-trip cleanly.
   - Keep `BACKEND_INTERNAL_URL="http://localhost:3000"`, `TEMPORAL_ADDRESS="temporal:7233"`, `RUN_CRON="true"`, and `IS_GENERAL="true"`.
   - Generate `JWT_SECRET` once in an untracked `.env` or secret manager; never rotate it lightly (invalidates all sessions) and never set `NOT_SECURED` in production.
   - After creating the admin user, optionally set `DISABLE_REGISTRATION="true"` (note: this also disables OIDC/OAuth user login) and raise `API_LIMIT` above the compose default `30` if batching API requests.
3. **Configure Cloudflare Tunnel (`cloudflared`):**
   - Route `https://<host>` to `http://localhost:4007` (host-installed `cloudflared`) or `http://postiz:5000` (if `cloudflared` shares `postiz-network` in Docker; never point a container to `localhost`).
   - Keep Temporal (`127.0.0.1:7233`) and Temporal UI (`127.0.0.1:8080`) bound to loopback only; never expose them through the tunnel.
4. **Ensure Public HTTPS Media Delivery:**
   - Instagram's Graph API fetches media from public HTTPS URLs. Either keep `STORAGE_PROVIDER="local"` (Next.js rewrites `/uploads/*` over your public HTTPS tunnel) or configure `STORAGE_PROVIDER="cloudflare"` with R2 custom domain + CORS.
   - Apply config edits with `docker compose down && docker compose up -d` (recreate containers, not just restart).

## 2. Meta Developer App & Instagram Professional OAuth

1. **Account & App Prerequisites:**
   - Convert the target Instagram account to a **Professional (Business or Creator)** account; personal accounts cannot publish via API.
   - In Meta for Developers, create a Business-portfolio app (`Other -> Business`). One Meta app can serve both Facebook and Instagram.
2. **Choose Provider Mode & Scopes:**
   - **Standalone (`__type: "instagram-standalone"`, recommended when no FB Page link is needed):**
     - Add **Instagram -> Business Login**; set redirect URI `https://<host>/integrations/social/instagram-standalone`.
     - Request `instagram_business_basic` and `instagram_business_content_publish` (publish requires basic).
     - Set `INSTAGRAM_APP_ID` and `INSTAGRAM_APP_SECRET` in Postiz env.
   - **Facebook Business (`__type: "instagram"`, required for Reels Audio API):**
     - Link the IG Professional account to a Facebook Page, configure **Login for Business** with redirect URI `https://<host>/integrations/social/instagram`, request `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `business_management`, and set `FACEBOOK_APP_ID` + `FACEBOOK_APP_SECRET`.
3. **Pre-Approval Testing & Container Constraints:**
   - Until Meta App Review approves Advanced Access, add each target IG handle under **App Roles -> Instagram Tester** and accept the invite at `instagram.com/accounts/manage_access/`.
   - Instagram Graph API publishes via two steps (`POST /{ig-user-id}/media` container -> `POST /{ig-user-id}/media_publish`): containers expire in 24h (max 400/24h), publishing is capped at **100 API posts per 24h** per account, images must be JPEG (`<= 8 MB`, `4:5` to `1.91:1`), videos H.264/AAC MP4 (`<= 30 fps`, `<= 1920x1080`), carousels `<= 20` items. Story link stickers and auto-reply agents are unsupported.

## 3. Public API v1 & MCP Workflows (Human-Approval Draft Gates)

1. **Public API v1 (`https://<host>/api/public/v1`):**
   - Authenticate every request with `Authorization: <api-key>` (no `Bearer` prefix; OAuth tokens use `pos_...`).
   - **Discover:** `GET /integrations` to resolve target channel `id` and `identifier` (`instagram` or `instagram-standalone`).
   - **Upload Media First:** `POST /upload` (`multipart/form-data` `file=@...`, optional `adjust=true`; if `true`, poll `GET /media/{id}/status` until `"ready"`) or `POST /upload-from-url`. Allowed MIMEs: JPEG, PNG, GIF, WebP, AVIF, BMP, TIFF, MP4. Never inline base64 into `/posts` (50 MB body limit).
   - **Stage Draft Only:** `POST /posts` with `"type": "draft"`, UTC `"date"`, `"shortLink": false`, `"tags": []`, and `posts[]` containing `integration.id`, `value: [{ content, image: [{ id, path, alt?, thumbnailTimestamp? }] }]`, and `settings: { __type, post_type: "post" | "story", is_trial_reel?, collaborators?, made_with_ai? }`.
2. **MCP Server (Streamable HTTP):**
   - Connect clients to `https://<host>/mcp/<api-key>` (or `https://<host>/mcp` with `Authorization: Bearer <api-key>`).
   - Sequence tool calls: `integrationList` -> `integrationSchema` -> optional `triggerTool` (`audioSearch` on `instagram` only) -> `uploadFromUrlTool` -> `integrationSchedulePostTool` with **`type: "draft"`** (wrap every paragraph in `<p>` tags; never nest `<u>` and `<strong>`) -> `postsListTool` to confirm `state: "DRAFT"`.
3. **Human-Approval Gate & Promotion:**
   - Default all automated/agent runs to `type: "draft"` so zero Temporal publish workflows start without review.
   - Review in Postiz Calendar (or share unlisted **Preview** links; treat links as public-unlisted since they lack auth and do not lock publishing).
   - Promote only after explicit human sign-off via UI or `PUT /public/v1/posts/{id}/status` with `{"status": "schedule"}` (moves `DRAFT -> QUEUE`; `{"status": "draft"}` cancels the Temporal workflow).

## 4. Verification & Readiness Gate

- [ ] `docker compose ps` shows `postiz`, `postiz-postgres`, `postiz-redis`, `temporal`, `temporal-postgresql`, and `temporal-elasticsearch` healthy; Temporal ports remain loopback-only.
- [ ] HTTPS login persists across page reload and `GET /api/public/v1/integrations` returns the connected IG channel (`disabled: false`).
- [ ] Test media URL returned by `POST /public/v1/upload` is publicly fetchable over `https://<host>` without auth.
- [ ] Automated API/MCP test creates a post with `type: "draft"`, confirmed as `DRAFT` in `postsListTool` / Calendar, and publishes only after manual promotion to `QUEUE`.

## Failure Modes to Avoid

- **OAuth `"Invalid state"` or Login Loop:** Mismatched `FRONTEND_URL` vs `NEXT_PUBLIC_BACKEND_URL` parent domains or plain HTTP dropping `Secure` cookies.
- **`cloudflared` Container Loopback Trap:** Pointing `config.yml` ingress to `http://localhost:4007` inside a Dockerized `cloudflared` routes to `cloudflared` itself instead of `http://postiz:5000`.
- **`"Insufficient developer role"` on IG Connect:** Missing **Instagram Tester** role or unaccepted tester invite before App Review approval.
- **Unattended Auto-Publishing:** Sending `type: "now"` or `type: "schedule"` from scripts/agents bypasses human review and triggers Temporal immediately.

See [references/sources.md](references/sources.md) for primary-source documentation URLs and exact schema/env references.
