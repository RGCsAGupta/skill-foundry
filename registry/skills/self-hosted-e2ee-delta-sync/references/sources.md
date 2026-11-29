# Primary Sources & Protocol Blueprints

Retrieved and verified on `2026-11-29`.

## Official Specifications & Documentation

### Cryptography & URI Privacy
- **NIST SP 800-38D — Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC**  
  https://csrc.nist.gov/pubs/sp/800/38/d/final  
  *Key requirements:* 96-bit (12-byte) IV recommended for performance and direct counter construction (§5.2.1.1); 128-bit authentication tag; strict uniqueness of `(Key, IV)` pair; random 96-bit IV invocation bound of $2^{32}$ per key (§8.3).
- **IETF RFC 5869 — HMAC-based Extract-and-Expand Key Derivation Function (HKDF)**  
  https://datatracker.ietf.org/doc/html/rfc5869  
  *Key requirements:* Extract-then-expand key derivation with SHA-256 (`HKDF-SHA256`) and explicit `info` context strings for domain separation across key versions or entity namespaces.
- **IETF RFC 3986 §3.5 — Uniform Resource Identifier (URI): Generic Syntax (Fragment)**  
  https://datatracker.ietf.org/doc/html/rfc3986#section-3.5  
  *Key requirements:* Fragment identifiers (`#...`) are resolved strictly client-side and stripped prior to HTTP transmission, keeping shared vault keys out of origin servers, CDNs, and access logs.

### Native Mobile Cryptography & Key Storage
- **Apple CryptoKit — `AES.GCM`**  
  https://developer.apple.com/documentation/cryptokit/aes/gcm  
  *Key APIs:* `AES.GCM.seal(_:using:nonce:authenticating:)`, `AES.GCM.open(_:using:authenticating:)`, and `AES.GCM.SealedBox.combined` (`12B nonce || ciphertext || 16B tag`).
- **Apple Security / Keychain — `kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly`**  
  https://developer.apple.com/documentation/security/ksecattraccessibleafterfirstunlockthisdeviceonly  
  *Key behavior:* Available for background tasks after initial post-boot unlock; excluded from iCloud/iTunes backups and device migration.
- **Android Keystore System**  
  https://developer.android.com/privacy-and-security/keystore  
  *Key behavior:* Hardware-backed (TEE / StrongBox) non-exportable AES-256-GCM Key-Encryption Key (KEK) used to wrap/unwrap cross-device shared Data-Encryption Keys (DEKs) and bearer tokens.
- **Android `javax.crypto.spec.GCMParameterSpec`**  
  https://developer.android.com/reference/javax/crypto/spec/GCMParameterSpec  
  *Key APIs:* `Cipher.getInstance("AES/GCM/NoPadding")` + `GCMParameterSpec(128, iv12Bytes)` + `cipher.updateAAD(aadBytes)` prior to `cipher.doFinal()`. Throws `AEADBadTagException` on tag or AAD mismatch.

### Database & Edge Transport
- **SQLite Write-Ahead Logging (WAL)**  
  https://sqlite.org/wal.html  
  *Key behavior:* Readers do not block writers and writers do not block readers; requires local filesystem (not NFS) and `busy_timeout` for concurrent writers.
- **SQLite `AUTOINCREMENT`**  
  https://sqlite.org/autoinc.html  
  *Key behavior:* Prevents reuse of previously deleted `ROWID` values—intentionally appropriate for monotonic sync delta cursors where sequence numbers must never recycle.
- **Cloudflare Error 524 — Origin Read Timeout**  
  https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-5xx-errors/error-524/  
  *Key behavior:* Default edge proxy read timeout (100–125s on standard plans) drops silent long-lived HTTP/SSE streams unless periodic heartbeat frames (`: ping\n\n`) are emitted or short HTTP pulls are used.
- **Cloudflare One — Connect Networks / Tunnel**  
  https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/  
  *Key behavior:* Outbound-only `cloudflared` tunnel connectivity without exposing origin ports or public IPs.

---

## Reference SQLite WAL Schema (Zero-Knowledge Server)

```sql
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA busy_timeout = 5000;
PRAGMA foreign_keys = ON;

CREATE TABLE vaults (
  vault_id TEXT PRIMARY KEY,
  min_available_seq INTEGER NOT NULL DEFAULT 0,
  created_at_ms INTEGER NOT NULL
);

CREATE TABLE vault_devices (
  device_id TEXT PRIMARY KEY,
  vault_id TEXT NOT NULL REFERENCES vaults(vault_id) ON DELETE CASCADE,
  token_hash TEXT NOT NULL UNIQUE, -- hex(SHA-256(deviceToken))
  created_at_ms INTEGER NOT NULL,
  last_seen_ms INTEGER NOT NULL
);

CREATE TABLE vault_invites (
  invite_hash TEXT PRIMARY KEY, -- hex(SHA-256(inviteCode))
  vault_id TEXT NOT NULL REFERENCES vaults(vault_id) ON DELETE CASCADE,
  expires_at_ms INTEGER NOT NULL,
  consumed_at_ms INTEGER
);

CREATE TABLE sync_deltas (
  seq INTEGER PRIMARY KEY AUTOINCREMENT,
  vault_id TEXT NOT NULL REFERENCES vaults(vault_id) ON DELETE CASCADE,
  client_op_id TEXT NOT NULL,
  device_id TEXT NOT NULL,
  entity_type TEXT NOT NULL,
  entity_id TEXT NOT NULL,
  updated_at_ms INTEGER NOT NULL,
  is_deleted INTEGER NOT NULL CHECK (is_deleted IN (0, 1)),
  schema_version INTEGER NOT NULL,
  key_version INTEGER NOT NULL,
  ciphertext_b64 TEXT NOT NULL, -- base64url(nonce_12B || ciphertext || tag_16B)
  received_at_ms INTEGER NOT NULL,
  UNIQUE (vault_id, client_op_id)
);

CREATE INDEX idx_sync_deltas_vault_seq ON sync_deltas (vault_id, seq);
```

## Cross-Platform AES-256-GCM Interop Contract

| Field | Format / Size | Notes |
| --- | --- | --- |
| `vaultKey` (or HKDF subkey) | 32 bytes (256 bits) | Client-only; never leaves device except via `#k=` fragment or local QR |
| `nonce` | 12 bytes (96 bits) | Fresh CSPRNG per encryption (`AES.GCM.Nonce()` / `SecureRandom`) |
| `tag` | 16 bytes (128 bits) | Appended immediately after ciphertext |
| `aad` | UTF-8 bytes | `v1\|<vaultId>\|<entityType>\|<entityId>\|<schemaVersion>\|<keyVersion>` |
| `ciphertext_b64` | Base64URL (no padding) | Encodes `nonce (12B) \|\| ciphertext (N B) \|\| tag (16B)` |
