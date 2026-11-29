---
name: android-native-compose-m3
description: Build, test, and verify production-grade 100% native Android Kotlin + Jetpack Compose Material 3 apps (AGP 9, OpenJDK 17, exact alarms, sensors, Glance widgets, Health Connect, on-device Gemini Nano Prompt API, PKCE Custom Tabs, and Pixel adb/android CLI QA). Use when creating or auditing native Android Kotlin/Compose apps or platform integrations. Do not use for Flutter, React Native, KMP iOS targets, or Wear OS Watch Faces.
license: MIT
metadata:
  version: "1.0.0"
  tags: [android, kotlin, jetpack-compose, material3, agp9, health-connect, gemini-nano, alarm-manager, glance, adb]
---

# Native Android (Kotlin + Compose Material 3 + AGP 9)

End-to-end blueprint for native Android apps built with `android create`, AGP 9 + built-in Kotlin, Material 3 Compose, platform hardware/health/AI APIs, and device QA. See `references/sources.md` for code snippets, manifest templates, and primary `developer.android.com` links.

## 1. Project Setup & Compose Material 3 UI

1. **Scaffold & Configure AGP 9 + JDK 17**:
   - Bootstrap via `android create empty-activity --name="..." --namespace="..." --application-id="..." --output=...`.
   - AGP 9 (`9.0.1`+) bundles **built-in Kotlin**: never apply `org.jetbrains.kotlin.android` or `kotlin-kapt`. Use `com.android.application`, `org.jetbrains.kotlin.plugin.compose`, and `com.google.devtools.ksp` (`>= 2.3.6` if using KSP).
   - Set `kotlin { jvmToolchain(17) }`, `compileOptions` Java 17, `buildFeatures { compose = true }`, and ensure `compileSdk`/`targetSdk` match a locally installed SDK (`android sdk list`, e.g., `36` if `37` is absent). Set Kotlin `>= 2.3` (e.g., `2.3.20` or `2.4`) when using ML Kit GenAI.
2. **Edge-to-Edge & Material 3 Core**:
   - Call `enableEdgeToEdge()` before `setContent {}` in `ComponentActivity.onCreate()`, set `android:windowSoftInputMode="adjustResize"` in `AndroidManifest.xml`, and apply `Scaffold`'s `innerPadding` / `WindowInsets`.
   - Structure screens with `Scaffold`, `NavigationBar`, `ModalBottomSheet`, and `SnackbarHost` (wire `actionLabel = "Undo"` and check `SnackbarResult.ActionPerformed`).
   - Hoist UI state in `ViewModel` + `StateFlow` collected via `collectAsStateWithLifecycle()`.
3. **Accessibility, Motion & Custom Charts**:
   - Enforce interactive touch targets `>= 48.dp` (`defaultMinSize(minWidth = 48.dp, minHeight = 48.dp)`); lift `toggleable`/`selectable` to parent rows and pass `onCheckedChange = null` to inner controls.
   - Compose `animate*AsState` honors `Settings.Global.ANIMATOR_DURATION_SCALE`; for custom Canvas/physics transitions provide a `LocalReducedMotion` `CompositionLocal` backed by `!ValueAnimator.areAnimatorsEnabled()` to snap instead of animating.
   - Pair every color state with icon/text/shape redundancy and add `semantics { contentDescription = ... }` to custom Compose `Canvas` charts.

## 2. Alarms, Sensors & App Widgets

1. **Exact Alarms & Reboot Recovery**:
   - Declare `USE_EXACT_ALARM` (strictly for alarm-clock/calendar core apps; auto-granted) or `SCHEDULE_EXACT_ALARM` (check `AlarmManager.canScheduleExactAlarms()`, launch `Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM` if missing, degrade to `setWindow()` if denied).
   - Schedule alarms with `AlarmManager.setAlarmClock(AlarmClockInfo(triggerMs, showIntent), fireIntent)` using `PendingIntent.FLAG_IMMUTABLE` to bypass Doze and surface system alarm UI.
   - Declare `RECEIVE_BOOT_COMPLETED` and a manifest `BootReceiver` (`android:enabled="false"` initially; toggle via `PackageManager.setComponentEnabledSetting` when alarms exist) to reschedule active alarms from local storage on `ACTION_BOOT_COMPLETED`.
2. **Alarm Audio & Haptics**:
   - Promote alarm firing to a Foreground Service (`mediaPlayback` / full-screen notification). Configure `MediaPlayer` with `AudioAttributes.USAGE_ALARM`, `isLooping = true`, and `setWakeMode(context, PowerManager.PARTIAL_WAKE_LOCK)`.
   - Use `VibratorManager` (`defaultVibrator`, `VIBRATE` permission) with `VibrationEffect.createWaveform(..., 0)` and `VibrationAttributes.USAGE_ALARM`. Always stop, cancel, and `release()` both on dismiss.
3. **Step Counter & Glance Widgets**:
   - Request runtime `ACTIVITY_RECOGNITION` (API 29+) for `Sensor.TYPE_STEP_COUNTER`. Values are cumulative since reboot: store baselines, handle counter resets when `reading < lastReading`, or sample periodically with `WorkManager`.
   - Build home widgets with Jetpack Glance (`GlanceAppWidget` + `GlanceAppWidgetReceiver` + `APPWIDGET_UPDATE` receiver) and `<appwidget-provider>` (`targetCellWidth`/`Height`, `minWidth`/`Height`, `initialLayout="@layout/glance_default_loading_layout"`).

## 3. Health Connect, Gemini Nano & PKCE OAuth

1. **Health Connect (`HealthConnectClient`)**:
   - Check `HealthConnectClient.getSdkStatus(context)` (`SDK_AVAILABLE`, `SDK_UNAVAILABLE_PROVIDER_UPDATE_REQUIRED`, `SDK_UNAVAILABLE`) and include `<queries><package android:name="com.google.android.apps.healthdata" /></queries>`.
   - Declare `READ_SLEEP`, `READ_HEART_RATE_VARIABILITY`, `READ_RESTING_HEART_RATE`, `READ_STEPS` plus **both** rationale handlers: `androidx.health.ACTION_SHOW_PERMISSIONS_RATIONALE` (API <= 33) and `android.intent.action.VIEW_PERMISSION_USAGE` activity-alias with `HEALTH_PERMISSIONS` + `START_VIEW_PERMISSION_USAGE` (API >= 34). Request via `PermissionController.createRequestPermissionResultContract()`.
   - Use `aggregate()` for `SleepSessionRecord.SLEEP_DURATION_TOTAL`, `StepsRecord.COUNT_TOTAL`, and `RestingHeartRateRecord.BPM_AVG` (system deduplicates by user source priority; do not hardcode `"android"` `DataOrigin` due to June 2026 Synthetic Package Names). For `HeartRateVariabilityRmssdRecord` or raw `SleepSessionRecord` stages, call `readRecords()` and merge overlapping intervals client-side by `metadata.dataOrigin` priority.
2. **On-Device Gemini Nano (`genai-prompt`)**:
   - Requires `minSdk >= 26`, Kotlin `>= 2.3`, and `com.google.mlkit:genai-prompt:1.0.0-beta5` backed by Pixel AICore.
   - Instantiate `Generation.getClient()`, check `checkStatus()` before inference (`AVAILABLE`, `DOWNLOADABLE` -> collect `download()` `DownloadStatus`, `DOWNLOADING`, `UNAVAILABLE` -> graceful non-AI fallback), keep inputs `< 4000` tokens, and call `close()` in `ViewModel.onCleared()`.
3. **PKCE OAuth + Keystore Storage**:
   - Generate a 32-byte `SecureRandom` `code_verifier`, SHA-256 Base64URL-no-pad `code_challenge` (`S256`), and random `state`. Open the auth URL with `CustomTabsIntent` (never `WebView`), catch `<scheme>://callback` in a `singleTask` Activity, verify `state`, and exchange the code.
   - Persist tokens in app-private `DataStore`/`SharedPreferences` encrypted via **Android Keystore** AES-256-GCM (`KeyGenParameterSpec`); avoid deprecated `EncryptedSharedPreferences`.

## 4. Build, Test & Real-Device QA Gate

Run all checks after final edits before declaring completion:
- [ ] **JVM Unit Tests & Debug APK Build** (OpenJDK 17):
  ```bash
  JAVA_HOME=/opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home \
    ./gradlew testDebugUnitTest assembleDebug
  ```
- [ ] **Deploy & Launch on Real Device / Emulator**:
  `adb install -r app/build/outputs/apk/debug/app-debug.apk` and launch main activity.
- [ ] **UI Tree & Visual Inspection**:
  Dump semantics/bounds via `android layout` and visually inspect `android screen capture -o screen.png` (check edge-to-edge insets, contrast, `>= 48.dp` targets, non-color indicators).
- [ ] **Zero-Crash Runtime Gate**:
  Exercise core flows (alarms/permissions/widget/OAuth/AI fallback) and verify `adb logcat -d | grep -E "FATAL EXCEPTION|AndroidRuntime"` is empty.

## 5. Failure Modes to Avoid

- **Applying `org.jetbrains.kotlin.android` under AGP 9**: Breaks built-in Kotlin configuration.
- **Skipping `canScheduleExactAlarms()` or `BootReceiver`**: Triggers `SecurityException` on Android 14+ or loses alarms after reboot.
- **Summing raw `StepsRecord` / `SleepSessionRecord` from `readRecords()`**: Double-counts phone + watch data; use `aggregate()` or interval deduplication.
- **Calling `generateContent()` without `checkStatus()` / `close()`**: Crashes on `DOWNLOADABLE`/`UNAVAILABLE` devices and leaks AICore bindings.
- **Using `EncryptedSharedPreferences` or `WebView` for OAuth**: Deprecated JetSec keyset corruption risk and insecure credential interception.
