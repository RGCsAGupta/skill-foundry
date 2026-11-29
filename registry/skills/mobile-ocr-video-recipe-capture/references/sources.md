# Primary Sources & Reference Notes

All primary sources verified on **2026-11-29**.

## 1. iOS On-Device OCR (`Vision`, `VisionKit`, `PhotosUI`)

- **Apple Vision — `VNRecognizeTextRequest`**
  - URL: https://developer.apple.com/documentation/vision/vnrecognizetextrequest
  - Key APIs: `recognitionLevel` (`.accurate` vs `.fast`), `usesLanguageCorrection`, `automaticallyDetectsLanguage` (iOS 16+), `recognitionLanguages`, `customWords`, `VNRecognizedTextObservation.topCandidates(_:)`.
- **Apple Vision — `VNImageRequestHandler` & Image Orientation**
  - URL: https://developer.apple.com/documentation/vision/vnimagerequesthandler
  - Key APIs: `init(cgImage:orientation:options:)`, `perform(_:)`. Always convert `UIImage.Orientation` to `CGImagePropertyOrientation` so camera sensor orientation matches pixel layout.
- **Apple VisionKit — `VNDocumentCameraViewController`**
  - URL: https://developer.apple.com/documentation/visionkit/vndocumentcameraviewcontroller
  - Key APIs: `VNDocumentCameraViewController.isSupported`, `VNDocumentCameraViewControllerDelegate`, `VNDocumentCameraScan.pageCount` and `imageOfPage(at:)`.
- **Apple PhotosUI — `PhotosPicker`**
  - URL: https://developer.apple.com/documentation/photosui/photospicker
  - Key detail: Out-of-process system picker; grants access only to user-selected items without broad Photo Library permissions.
- **Apple Privacy — `NSCameraUsageDescription`**
  - URL: https://developer.apple.com/documentation/bundleresources/information-property-list/nscamerausagedescription
  - Key detail: Required in `Info.plist` whenever the app accesses the camera (`AVFoundation`, `UIImagePickerController`, or `VNDocumentCameraViewController`); omitting it terminates the app on camera access.

### iOS Orientation Mapping Reference
Map `UIImage.Orientation` to `CGImagePropertyOrientation`:
- `.up -> .up`, `.down -> .down`, `.left -> .left`, `.right -> .right`
- `.upMirrored -> .upMirrored`, `.downMirrored -> .downMirrored`, `.leftMirrored -> .leftMirrored`, `.rightMirrored -> .rightMirrored`

## 2. Android On-Device OCR (`ML Kit v2`, `ActivityResultContracts`, `FileProvider`)

- **Google ML Kit — Text Recognition v2 (Android)**
  - URL: https://developers.google.com/ml-kit/vision/text-recognition/v2/android
  - Dependencies:
    - Bundled (offline-ready, ~4 MB per script, `minSdk >= 23`): `com.google.mlkit:text-recognition:16.0.1`
    - Unbundled (Play Services dynamic download, ~260 KB): `com.google.android.gms:play-services-mlkit-text-recognition`
    - Additional script modules available for Chinese, Devanagari, Japanese, and Korean.
  - Key APIs: `TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)`, `InputImage.fromFilePath(context, uri)`, `InputImage.fromBitmap(bitmap, rotationDegrees)`, `recognizer.process(image)`, `recognizer.close()`.
- **Android Developers — Photo Picker (`PickVisualMedia`)**
  - URL: https://developer.android.com/training/data-storage/shared/photopicker
  - Key detail: Uses `ActivityResultContracts.PickVisualMedia` with `PickVisualMediaRequest(PickVisualMedia.ImageOnly)`. Requires zero runtime storage/media permissions and is backported via Google Play Services.
- **Android Developers — `ActivityResultContracts.TakePicture` & `FileProvider`**
  - URL: https://developer.android.com/reference/androidx/activity/result/contract/ActivityResultContracts.TakePicture
  - URL: https://developer.android.com/reference/androidx/core/content/FileProvider
  - Key detail: Declare `androidx.core.content.FileProvider` in `AndroidManifest.xml` with `android:exported="false"`, `android:grantUriPermissions="true"`, and a `res/xml/file_paths.xml` `<cache-path>` entry. Delegating capture via `TakePicture` does not require storage permissions; clean up temp cache files after OCR completes.

## 3. Short-Form Video oEmbed & SSRF Defense

- **YouTube oEmbed & Embedded Player Docs**
  - Docs URL: https://developers.google.com/youtube/player_parameters
  - oEmbed endpoint: `https://www.youtube.com/oembed?url=<encoded-video-url>&format=json`
  - Supported URL shapes to normalize: `youtube.com/watch?v={id}`, `youtube.com/shorts/{id}`, `youtu.be/{id}`, `m.youtube.com/watch?v={id}`.
  - Public watch page metadata (`shortDescription`, publicly exposed `captionTracks` / `timedtext`) is best-effort and may be unavailable on private, age-gated, or captionless videos.
- **TikTok Embed & oEmbed Documentation**
  - Docs URL: https://developers.tiktok.com/doc/embed-videos
  - oEmbed endpoint: `https://www.tiktok.com/oembed?url=<encoded-video-url>`
  - Note: Short share links (`vm.tiktok.com`, `vt.tiktok.com`) redirect to canonical URLs; validate every redirect hop under SSRF rules before querying oEmbed.
- **Meta / Instagram oEmbed Documentation**
  - Docs URL: https://developers.facebook.com/docs/instagram-platform/oembed
  - Endpoint: `https://graph.facebook.com/<api-version>/instagram_oembed?url=<encoded-url>` (requires Meta App/Client access token and oEmbed Read feature approval; private accounts and Stories are unsupported).
  - When unauthenticated or rate-limited/login-gated, fall back cleanly to asking the user to paste the caption text.
- **OWASP Server-Side Request Forgery (SSRF) Prevention Cheat Sheet**
  - URL: https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html
  - Key mitigations:
    1. Enforce HTTPS-only, standard port 443, and strict host allowlists where applicable.
    2. Resolve all DNS `A`/`AAAA` records and reject loopback, RFC 1918 private networks, RFC 6598 shared address space, link-local / cloud metadata ranges, multicast, and IPv6 ULA / link-local / IPv4-mapped non-public addresses.
    3. Prevent DNS rebinding (TOCTOU) by pinning connections to the validated IP while preserving HTTP `Host`, TLS SNI, and certificate verification.
    4. Disable automatic redirect following; manually inspect and re-validate every `3xx` `Location` target with a low hop cap.

## 4. LLM Structuring & Prompt-Injection Defense

- **OWASP Top 10 for LLM Applications — LLM01: Prompt Injection**
  - URL: https://genai.owasp.org/llmrisk/llm01-prompt-injection/
  - Key mitigations:
    1. Treat all OCR text, video titles, descriptions, and captions as untrusted data; separate instructions from data using explicit boundary tags.
    2. Never rely on JSON mode or a secondary LLM alone for security; enforce deterministic schema validation (Zod, Pydantic, JSON Schema) in trusted application code.
    3. Bound input size and output field lengths/enums; do not allow extracted text to trigger privileged tool calls or state mutations without explicit user confirmation.
