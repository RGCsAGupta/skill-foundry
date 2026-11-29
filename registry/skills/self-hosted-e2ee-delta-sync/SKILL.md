---
name: self-hosted-e2ee-delta-sync
description: >-
  Designs and implements a zero-knowledge end-to-end encrypted (E2EE) delta-log sync protocol for self-hosted backends (e.g., Node/Fastify + SQLite WAL behind Cloudflare Tunnel) syncing across native iOS (CryptoKit/SwiftData) and Android (javax.crypto/Keystore/Room) clients. Use when building passwordless multi-device household/vault sync without plaintext server exposure or third-party crypto SDKs. Do not use for plaintext REST CRUD APIs, real-time collaborative CRDT text editors, or managed cloud sync services.
license: MIT
metadata:
  version: "1.0.0"
  tags: [e2ee, aes-gcm, hkdf, sqlite-wal, delta-sync, ios, android, cryptokit, keystore, cloudflare-tunnel]
---

# Self-Hosted E2EE Delta-Log Sync

Design and ship a zero-knowledge, offline-first delta-log sync engine across native iOS and Android clients backed by a lightweight self-hosted HTTP + SQLite WAL server.

## 1. Cryptographic Design (Native Zero-Dependency)

1. **Cipher & Nonce (NIST SP 800-38D):**
   - Use **AES-256-GCM** with a fresh cryptographically random **96-bit (12-byte) nonce** per encryption and a **128-bit (16-byte) authentication tag**.
   - Never reuse a `(key, nonce)` pair. Track encryption volume or rotate `keyVersion` well before NIST's $2^{32}$ random-IV limit per key.
2. **Optional Subkey Derivation (RFC 5869):**
   - Derive purpose-scoped 256-bit subkeys from the 256-bit vault root key via **HKDF-SHA256** (`info` domain separators such as `"e2ee-sync:v1:records"` or `"e2ee-sync:v1:epoch:<keyVersion>"`).
3. **Canonical Associated Authenticated Data (AAD):**
   - Bind unencrypted routing metadata to every ciphertext using deterministic UTF-8 framing:
     `v1|<vaultId>|<entityType>|<entityId>|<schemaVersion>|<keyVersion>`
   - Enforce strict character sets (`[A-Za-z0-9_-]`) for IDs/types or use length-prefixed framing (`<len>:<val>`) so delimiter injection cannot forge AAD boundaries.
   - Server validates structural metadata but never trusts it without client AAD verification.
4. **Cross-Platform Wire Format:**
   - Encode every encrypted blob as `base64url(nonce_12B || ciphertext || tag_16B)`.
   - On **iOS (CryptoKit)**, `AES.GCM.seal(plaintext, using: key, nonce: AES.GCM.Nonce(), authenticating: aad).combined` outputs `nonce || ciphertext || tag` directly; `AES.GCM.open(SealedBox(combined: blob), using: key, authenticating: aad)` verifies and decrypts.
   - On **Android (`javax.crypto`)**, `Cipher.getInstance("AES/GCM/NoPadding")` initialized with `SecretKeySpec(rawKey, "AES")` and `GCMParameterSpec(128, random12ByteNonce)` plus `cipher.updateAAD(aad)` produces `ciphertext || tag` from `doFinal()`; prepend the 12-byte nonce to match iOS byte-for-byte.
5. **Hardware-Protected Key Storage:**
   - **iOS:** Persist the 32-byte vault key and per-device bearer token in Keychain with `kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly` (allows background sync after first unlock; excluded from iCloud/iTunes backups).
   - **Android:** Generate a non-exportable AES-256-GCM Key-Encryption Key (KEK) in `AndroidKeyStore` (`BLOCK_MODE_GCM`, `ENCRYPTION_PADDING_NONE`, `setRandomizedEncryptionRequired(true)`). Wrap the 32-byte vault key (DEK) and bearer token using the KEK, store wrapped blobs in private app storage excluded from Android Auto Backup, and unwrap in memory only when syncing.

## 2. Zero-PII Passwordless Vault Pairing & Auth

1. **Vault Creation:** Client generates a 256-bit `vaultKey` locally and calls `POST /sync/vaults` with zero user PII. Server returns opaque UUIDs `{ vaultId, deviceId }` and a 256-bit random `deviceToken`, storing only `SHA-256(deviceToken)` (verified in constant time).
2. **Fragment-Only Key Transfer (RFC 3986 §3.5):**
   - Inviter calls `POST /sync/invites` to mint a short-lived (5–10 min TTL), single-use, rate-limited `inviteCode`.
   - Encode pairing QR/deep links as `https://<host>/pair?c=<inviteCode>#k=<base64url(vaultKey)>`. Per RFC 3986 §3.5, URI fragments (`#...`) are stripped client-side and never sent over HTTP or logged by servers/CDNs.
   - Joiner parses `#k=` locally, redeems `inviteCode` via `POST /sync/join` (atomically consuming the invite) to obtain its own `deviceId` + `deviceToken`, then persists `vaultKey` and `deviceToken` securely.
3. **Individual Device Revocation:** `DELETE /sync/devices/:deviceId` deletes that device's `tokenHash` immediately. To revoke decryption rights after suspected compromise, increment `keyVersion`, rotate `vaultKey`, re-encrypt live records, and re-pair trusted devices.

## 3. SQLite WAL Delta-Log Protocol

1. **SQLite Durability & Concurrency:**
   - Set `PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA busy_timeout=5000; PRAGMA foreign_keys=ON;`.
   - Maintain a strictly monotonic, non-reusable `seq INTEGER PRIMARY KEY AUTOINCREMENT` on `sync_deltas` (justified per SQLite docs to prevent cursor reuse after compaction) indexed by `(vault_id, seq)` and `UNIQUE(vault_id, client_op_id)`.
2. **Idempotent Batched Push (`POST /sync/push`):**
   - Accept bounded batches (e.g., `<= 100` ops, `<= 1 MB` request body, `<= 64 KB` per record).
   - Each op contains `{ clientOpId, entityType, entityId, updatedAtMs, isDeleted, schemaVersion, keyVersion, ciphertextB64 }`.
   - Inside one `BEGIN IMMEDIATE` transaction, ignore or return existing `seq` for duplicate `(vault_id, client_op_id)` and append new rows atomically.
3. **Deterministic LWW & Soft-Delete Tombstones:**
   - Clients maintain a local outbox queue and apply remote deltas using deterministic Last-Write-Wins on `(updatedAtMs, deviceId)` (highest tuple wins; `deviceId` breaks clock ties).
   - Represent deletes as encrypted tombstones (`isDeleted: true`, minimal ciphertext) retained for a compaction window (e.g., 30–90 days). Track `minAvailableSeq` per vault; if a client pulls `sinceSeq < minAvailableSeq`, return `410 Gone` (`resyncRequired: true`) to trigger full state re-bootstrap.
4. **Bounded Pull Pagination (`GET /sync/pull?sinceSeq=N&limit=200`):**
   - Clamp `limit` server-side (e.g., `<= 250`), return `{ items, nextSeq, hasMore, serverTimeMs }` ordered by `seq ASC`.
   - Clients advance persisted `lastSyncedSeq` **only after** decrypting, verifying AAD, and committing the full page transactionally to SwiftData/Room.
5. **Cloudflare Tunnel-Safe Refresh:**
   - Default to short HTTP pulls on app foreground, post-write debounce (1–3s), pull-to-refresh, and active-screen polling (15–30s) to avoid proxy timeouts.
   - If optional SSE wakeups (`GET /sync/events`) are used behind Cloudflare Tunnel, send `: ping\n\n` heartbeat comments every 20–25s (well below Cloudflare's 100–125s Error 524 proxy read timeout), emit only `{ latestSeq }` wakeup hints, and fall back to HTTP pull on disconnect.

## 4. Verification & Security Gate

Before shipping, verify every gate passes:
- [ ] **Zero-Plaintext Audit:** Inspect server DB, structured logs, and error paths—zero plaintext entity fields, vault keys, or raw bearer tokens appear anywhere.
- [ ] **Cross-Platform Crypto Vector Test:** Fixed 256-bit key + 96-bit nonce + plaintext + canonical AAD yields byte-identical `nonce || ciphertext || tag` across iOS CryptoKit, Android `javax.crypto`, and backend test harness.
- [ ] **Tamper & AAD Binding Tests:** Flipping 1 bit in nonce, ciphertext, or tag, or mutating any AAD field (`vaultId`, `entityType`, `entityId`, `schemaVersion`, `keyVersion`) fails decryption (`authenticationFailure` / `AEADBadTagException`).
- [ ] **Nonce Uniqueness Test:** Encrypting identical plaintext twice produces distinct 12-byte nonces and distinct ciphertexts.
- [ ] **Idempotency & Conflict Tests:** Replaying identical `clientOpId` returns the same `seq` without duplicate rows; equal `updatedAtMs` breaks deterministically via `deviceId`; tombstones delete across offline devices.
- [ ] **Abuse & Lifecycle Controls:** Strict rate limits on `/invites` and `/join`, single-use invite expiry, payload/batch size caps, `minAvailableSeq` compaction handling, and immediate `401` after device revocation.

## Failure Modes to Avoid

- **Raw Keystore Import Mistake on Android:** Do not try to put a cross-device shared vault key directly into `AndroidKeyStore` expecting exportability; wrap the shared DEK with a Keystore KEK instead.
- **Tag-Length or Concatenation Mismatch:** Always specify 128-bit tags in `GCMParameterSpec(128, nonce)` and prepend the 12-byte nonce to `cipher.doFinal()` so Android matches CryptoKit's `.combined`.
- **Key in Query String:** Never pass `vaultKey` in `?k=...`; query strings leak into HTTP logs, reverse proxies, and Cloudflare analytics. Use `#k=...` fragments exclusively.
- **Advancing Cursor Before Local Commit:** Never persist `nextSeq` before decrypting and writing the batch to SwiftData/Room, or crashes silently skip records.
- **Unbounded SSE Behind Tunnel:** Never hold silent SSE streams open past ~60s behind Cloudflare Tunnel without heartbeats, or clients hit Error 524 loops.

See [references/sources.md](references/sources.md) for official primary-source standards, API references, and schema blueprints.
