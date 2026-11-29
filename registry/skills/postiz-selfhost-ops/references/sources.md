# Primary Sources & Reference Notes (Retrieved 2026-11-29)

## Postiz Official Documentation & Compose Repository

- **Official Docker Compose (v2.12+ Temporal Stack):**
  https://github.com/gitroomhq/postiz-docker-compose/blob/main/docker-compose.yaml
- **Docker Compose Install Guide:**
  https://docs.postiz.com/self-host/installation/docker-compose
- **Temporal Migration Guide (v2.11.2 -> v2.12.0+):**
  https://docs.postiz.com/self-host/installation/migration
- **Architecture Overview:**
  https://docs.postiz.com/self-host/architecture
- **Environment Variables Reference:**
  https://docs.postiz.com/self-host/configuration/reference
- **Uploads & Storage (`local` vs `cloudflare` R2):**
  https://docs.postiz.com/self-host/configuration/uploads
- **Cloudflare R2 Configuration:**
  https://docs.postiz.com/self-host/configuration/r2
- **Self-Host Troubleshooting (`Invalid state`, `NOT_SECURED`, CORS, SSRF):**
  https://docs.postiz.com/self-host/troubleshooting
- **Instagram Provider Setup (`instagram` & `instagram-standalone`):**
  https://docs.postiz.com/self-host/providers/instagram

## Postiz Public API v1 & MCP Server

- **Public API Overview (Auth, Rate Limits, Errors):**
  https://docs.postiz.com/public-api/introduction
- **List Integrations (`GET /public/v1/integrations`):**
  https://docs.postiz.com/public-api/integrations/list
- **Upload File (`POST /public/v1/upload`):**
  https://docs.postiz.com/public-api/uploads/upload-file
- **Create Post (`POST /public/v1/posts` — `now` | `schedule` | `draft`):**
  https://docs.postiz.com/public-api/posts/create
- **Change Post Status (`PUT /public/v1/posts/{id}/status`):**
  https://docs.postiz.com/public-api/posts/change-status
- **Instagram Public API Settings (`instagram` & `instagram-standalone`):**
  https://docs.postiz.com/public-api/providers/instagram
- **Uploads & Media Troubleshooting (50 MB limit, MIME allowlist, H.264/AAC):**
  https://docs.postiz.com/general/troubleshooting/uploads
- **MCP Client Setup (Self-Hosted URL & Bearer Auth):**
  https://docs.postiz.com/mcp/setup
- **MCP Tools Reference (`integrationList`, `integrationSchema`, `integrationSchedulePostTool`, `postsListTool`, `triggerTool`):**
  https://docs.postiz.com/mcp/tools
- **Sharing Posts for Approval (Preview Links & Limits):**
  https://docs.postiz.com/general/approvals

## Cloudflare Tunnel & Meta Instagram Platform

- **Cloudflare Tunnel — Create Remote Tunnel:**
  https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/get-started/create-remote-tunnel/
- **Cloudflare Tunnel — Local Configuration File & Ingress:**
  https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/configure-tunnels/local-management/configuration-file/
- **Meta Instagram Platform — Content Publishing (Graph API):**
  https://developers.facebook.com/docs/instagram-platform/content-publishing
- **Meta Instagram Platform — Business Login for Instagram:**
  https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/business-login
- **Meta Instagram Platform — Content Publishing with Instagram Login (`instagram_business_basic`, `instagram_business_content_publish`):**
  https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/content-publishing

## Verified Key Facts Distilled

1. **Docker Compose Ports & Images (`postiz-docker-compose`):**
   - `postiz` (`ghcr.io/gitroomhq/postiz-app:latest`): `4007:5000`, `API_LIMIT: 30` (app default `90`), `BACKEND_INTERNAL_URL: http://localhost:3000`, `TEMPORAL_ADDRESS: temporal:7233`.
   - Temporal stack: `temporalio/auto-setup:1.28.1` (`127.0.0.1:7233:7233`), `temporalio/ui:2.34.0` (`127.0.0.1:8080:8080`), `postgres:16`, `elasticsearch:7.17.27`.
   - App DB/Cache: `postgres:17-alpine`, `redis:7.2`.
2. **Instagram Provider Variants in Postiz:**
   - `instagram-standalone`: Uses `INSTAGRAM_APP_ID` / `INSTAGRAM_APP_SECRET`, redirect `/integrations/social/instagram-standalone`, Business Login scopes (`instagram_business_basic`, `instagram_business_content_publish`), no Facebook Page needed, no Reels Audio API.
   - `instagram`: Uses `FACEBOOK_APP_ID` / `FACEBOOK_APP_SECRET`, redirect `/integrations/social/instagram`, Login for Business scopes (`instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `business_management`), supports `settings.audio` via `audioSearch`.
3. **Human-Approval Gate Mechanics:**
   - `POST /public/v1/posts` with `type: "draft"` creates a `DRAFT` post with no Temporal workflow started.
   - `PUT /public/v1/posts/{id}/status` with `{"status": "schedule"}` transitions `DRAFT -> QUEUE` and starts the Temporal publishing workflow; `{"status": "draft"}` terminates any running workflow and returns to `DRAFT`.
