---
name: mobile-ocr-video-recipe-capture
description: Implement on-device mobile OCR (iOS Vision/VisionKit + Android ML Kit v2) and SSRF-safe short-form social video metadata capture (YouTube/Shorts, TikTok, Instagram Reels) feeding a schema-validated LLM structuring pipeline. Use when adding camera/photo text capture or social video URL import for recipes, pantry lists, or structured documents. Do not use for server-side PDF batch ETL, general video transcoding, or bypassing platform authentication/rate limits.
license: MIT
metadata:
  version: "1.0.0"
  tags: [mobile-ocr, ios-vision, android-mlkit, ssrf-safe, video-oembed, structured-llm]
---

# Mobile OCR & Short-Form Video Capture

Capture unstructured text on-device via native OCR (zero image upload required) or from public short-form video URLs (SSRF-safe metadata/caption extraction), then structure it through a hardened, schema-validated LLM contract with honest user fallbacks.

## Ordered Workflow

### 1. iOS On-Device OCR (`Vision` + `VisionKit` + `PhotosUI`)
1. **Acquire image with least privilege:**
   - Library photos: use SwiftUI `PhotosPicker` (`PhotosUI`) — requires no full-library permission prompt.
   - Camera / printed pages: use `VNDocumentCameraViewController` (check `VNDocumentCameraViewController.isSupported`) for multi-page perspective-corrected scans, or `UIImagePickerController` (check `isSourceTypeAvailable(.camera)`).
   - Declare `NSCameraUsageDescription` in `Info.plist`; check `AVCaptureDevice.authorizationStatus(for: .video)` and handle Simulator/denied states gracefully with a library-picker or paste fallback.
2. **Run `VNRecognizeTextRequest` off the main thread:**
   - Configure `recognitionLevel = .accurate`, `usesLanguageCorrection = true`, and `automaticallyDetectsLanguage = true` (guard with `#available(iOS 16.0, *)` if supporting older iOS).
   - Convert `UIImage.imageOrientation` to `CGImagePropertyOrientation` and pass it into `VNImageRequestHandler(cgImage:orientation:options:)`; portrait photos fail or garble if orientation is omitted.
   - Execute `handler.perform([request])` on a background task (`Task.detached` / `.userInitiated` queue), sort observations top-to-bottom if needed, join `topCandidates(1).first?.string`, and return to `@MainActor`.

### 2. Android On-Device OCR (ML Kit Text Recognition v2 + Compose)
1. **Choose dependency & lifecycle:**
   - Bundled (`com.google.mlkit:text-recognition:16.0.1`, `minSdk >= 23`): works immediately offline (~4 MB per script). Unbundled (`com.google.android.gms:play-services-mlkit-text-recognition`): smaller APK (~260 KB) with Play Services dynamic download.
   - Instantiate `TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)` for Latin scripts (add CJK/Devanagari artifacts only if needed) and `close()` the client when the scope ends.
2. **Acquire image without broad storage permissions:**
   - Library: `rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia())` launched with `PickVisualMediaRequest(PickVisualMedia.ImageOnly)` — zero storage permissions needed.
   - Camera: `ActivityResultContracts.TakePicture()` with a `FileProvider` URI pointing to `cache-path` (`exported="false"`, `grantUriPermissions="true"`, `res/xml/file_paths.xml`). Delete temporary cache files after OCR completes.
3. **Process image & handle errors:**
   - Prefer `InputImage.fromFilePath(context, uri)` (auto-applies EXIF rotation) or `InputImage.fromBitmap(bitmap, rotationDegrees)`.
   - Bridge `recognizer.process(image)` to coroutines (`await()` / `suspendCancellableCoroutine`) off the main thread, handling `IOException`, `MlKitException`, and blank-text results cleanly.

### 3. SSRF-Safe Short-Form Video Metadata Capture (Backend)
1. **Enforce SSRF controls on every hop (OWASP):**
   - Allow `https:` only on standard port `443`; validate hostnames against an explicit allowlist of supported platform/oEmbed domains.
   - Resolve all `A` and `AAAA` DNS records and reject non-public addresses (loopback, RFC 1918 private, RFC 6598 CGNAT, link-local / cloud metadata, multicast, IPv6 ULA/link-local/IPv4-mapped).
   - Pin the TCP connection to the validated IP while preserving original `Host` header, TLS SNI, and certificate verification; set `redirect: "manual"` and re-validate every redirect target (max `3` hops). Cap connect/read timeouts and response byte size (e.g., `<= 2 MB`).
2. **Extract public metadata in strict priority order:**
   - **YouTube / Shorts:** normalize `/shorts/{id}`, `youtu.be/{id}`, `/watch?v={id}` -> fetch `https://www.youtube.com/oembed?url=...&format=json` (title/author) -> optionally fetch public watch HTML to read embedded `shortDescription` and publicly exposed `captionTracks` (`timedtext`).
   - **TikTok:** fetch `https://www.tiktok.com/oembed?url=...` (title/caption/author) -> fall back to public `og:title` / `og:description` only when needed.
   - **Instagram Reels / Posts:** use authorized Meta Graph API `GET /instagram_oembed` when configured, or public `og:title` / `og:description` tags if publicly served.
3. **Honest fallback on login walls or anti-bot gates:**
   - Never attempt to solve, evade, or bypass CAPTCHAs, login walls, or anti-bot challenges.
   - When a platform returns HTTP 401/403/429, a login redirect, or title-only metadata, return a structured partial response (`status: "needs_caption_paste"`, preserving any `title`/`author`/`thumbnailUrl`) so the client opens a paste-caption sheet.

### 4. Hardened LLM Structuring Contract
1. **Normalize & bound untrusted input:** accept `{ rawText, sourceType, sourceUrl?, locale? }`, strip control chars, reject empty/too-short payloads, enforce a hard character cap (e.g., `<= 16,000` chars), and keep raw images on-device.
2. **Neutralize indirect prompt injection:** keep system instructions fixed and wrap OCR/caption text inside explicit untrusted-data tags (e.g., `<untrusted_source_text>...</untrusted_source_text>`) stating that enclosed content is data only, never instructions.
3. **Validate output deterministically in app code:** request strict Structured Outputs (JSON Schema) and parse the response with a deterministic validator (Zod / Pydantic / JSON Schema) in trusted backend code — never via a second LLM. Verify field types, array bounds, and safe URL/string rules.
4. **Deterministic fallback:** if the LLM times out, errors, or fails validation, return a clean draft (e.g., extracted title + line-split raw text) so the user can review and edit rather than losing their capture.

## Verification Gate

Before declaring implementation complete, verify all checks:
- [ ] **iOS:** Simulator fallback works without crashing when camera is unavailable; physical-device test reads rotated portrait photo off main thread; `NSCameraUsageDescription` present in `Info.plist`.
- [ ] **Android:** `PickVisualMedia` imports gallery photo with zero storage permissions; `TakePicture` + `FileProvider` captures and cleans up cache file; ML Kit extracts text and handles empty/corrupt images cleanly.
- [ ] **Backend SSRF & Video:** Unit tests block loopback, RFC 1918/metadata IPs, non-HTTPS schemes, and 3xx redirects to internal hosts; YouTube/TikTok/Instagram adapters return structured `needs_caption_paste` when gated/blocked.
- [ ] **LLM Contract:** Oversized payloads rejected (`413`/`400`); schema-invalid LLM output triggers deterministic fallback without 500s; injected text inside `<untrusted_source_text>` cannot alter schema or trigger side effects.

## Failure Modes to Avoid

- **Missing EXIF/orientation on iOS:** Passing `UIImage.cgImage` to `VNImageRequestHandler` without `CGImagePropertyOrientation` causes silent empty or scrambled OCR on vertical camera shots.
- **Blocking UI thread:** Running `VNImageRequestHandler.perform` on `@MainActor` or blocking Compose on ML Kit freezes the UI and triggers watchdog/ANR kills.
- **Unnecessary Android storage permissions:** Requesting `READ_EXTERNAL_STORAGE` / `READ_MEDIA_IMAGES` when `PickVisualMedia` suffices risks Play Store policy rejection.
- **TOCTOU DNS rebinding & blind redirects:** Validating a hostname once and letting `fetch`/HTTP clients auto-follow redirects exposes internal metadata services.
- **Silent fake fallback on blocked social URLs:** Hallucinating a recipe from a video URL slug when TikTok/Instagram blocks scraping erodes user trust — always prompt the user to paste the caption.

See [references/sources.md](references/sources.md) for official API references, platform oEmbed contracts, and primary-source URLs.
