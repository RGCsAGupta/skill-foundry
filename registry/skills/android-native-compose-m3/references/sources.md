# Primary Sources & Reference Snippets

Last verified: `2026-11-29`

## 1. Official Primary-Source Citations (`developer.android.com`)

### Build System, Kotlin, Edge-to-Edge & Material 3
1. **Android Gradle Plugin 9.0.x Release Notes** — Built-in Kotlin, new DSL defaults, Java 11/17 toolchain  
   https://developer.android.com/build/releases/agp-9-0-0-release-notes
2. **Migrate to Built-in Kotlin (AGP 9)** — Removing `org.jetbrains.kotlin.android` and `kapt` -> `ksp`  
   https://developer.android.com/build/migrate-to-built-in-kotlin
3. **Set up Edge-to-Edge in Compose** — `enableEdgeToEdge()`, `adjustResize`, system bar & IME insets  
   https://developer.android.com/develop/ui/compose/system/setup-e2e
4. **Material 3 Navigation Bar, Bottom Sheets & Snackbars**  
   - https://developer.android.com/develop/ui/compose/components/navigation-bar  
   - https://developer.android.com/develop/ui/compose/components/bottom-sheets  
   - https://developer.android.com/develop/ui/compose/quick-guides/content/create-snackbar-notification
5. **Compose Accessibility Defaults & 48dp Touch Targets**  
   https://developer.android.com/develop/ui/compose/accessibility/api-defaults
6. **ValueAnimator & System Animation Scale (`areAnimatorsEnabled`)**  
   https://developer.android.com/reference/android/animation/ValueAnimator#areAnimatorsEnabled()

### Alarms, Haptics, Sensors & Glance App Widgets
7. **Schedule Alarms (`AlarmManager`)** — `setAlarmClock`, `setWindow`, `RECEIVE_BOOT_COMPLETED`  
   https://developer.android.com/develop/background-work/services/alarms
8. **Schedule Exact Alarm Changes (Android 14+)** — `USE_EXACT_ALARM` vs `SCHEDULE_EXACT_ALARM`, `canScheduleExactAlarms()`  
   https://developer.android.com/about/versions/14/changes/schedule-exact-alarms
9. **Android Haptics APIs (`VibratorManager`, `VibrationEffect`, `VibrationAttributes.USAGE_ALARM`)**  
   https://developer.android.com/develop/ui/views/haptics/haptics-apis
10. **MediaPlayer Basics & Wake Locks (`AudioAttributes.USAGE_ALARM`)**  
    https://developer.android.com/media/platform/mediaplayer/basics
11. **Motion Sensors & Step Counter (`TYPE_STEP_COUNTER`, `ACTIVITY_RECOGNITION`)**  
    - https://developer.android.com/develop/sensors-and-location/sensors/sensors_motion  
    - https://developer.android.com/health-and-fitness/fitness/basic-app/read-step-count-data
12. **Create an App Widget with Jetpack Glance** — `GlanceAppWidgetReceiver`, `AppWidgetProviderInfo`  
    https://developer.android.com/develop/ui/compose/glance/create-app-widget

### Health Connect, On-Device Gemini Nano & PKCE OAuth
13. **Health Connect Sleep Sessions & Data Types** (`SleepSessionRecord`, `HeartRateVariabilityRmssdRecord`, `RestingHeartRateRecord`, `StepsRecord`)  
    - https://developer.android.com/health-and-fitness/health-connect/features/sleep-sessions  
    - https://developer.android.com/health-and-fitness/health-connect/data-types
14. **Health Connect Read & Aggregate Data (Deduplication & June 2026 SPN Attribution)**  
    - https://developer.android.com/health-and-fitness/health-connect/read-data  
    - https://developer.android.com/health-and-fitness/health-connect/aggregate-data
15. **ML Kit GenAI Prompt API (Gemini Nano via AICore)** — `com.google.mlkit:genai-prompt:1.0.0-beta5`, `Generation.getClient()`, Kotlin `>= 2.3`  
    - https://developer.android.com/ai/gemini-nano  
    - https://developer.android.com/ml-kit/genai/prompt/android
16. **Android Custom Tabs & Keystore Security** — `CustomTabsIntent`, PKCE `S256`, Keystore AES-GCM (replacing deprecated `EncryptedSharedPreferences`)  
    - https://developer.android.com/develop/ui/views/layout/webapps/overview-of-android-custom-tabs  
    - https://developer.android.com/privacy-and-security/keystore

---

## 2. Verified Reference Snippets

### AGP 9 `gradle/libs.versions.toml` & `app/build.gradle.kts` (from `android create empty-activity`)

```toml
[versions]
androidGradlePlugin = "9.0.1"
kotlin = "2.3.20" # Use >= 2.3 (e.g. 2.3.20 or 2.4.x) for ML Kit GenAI
androidxComposeBom = "2026.03.01"

[plugins]
android-application = { id = "com.android.application", version.ref = "androidGradlePlugin" }
compose-compiler = { id = "org.jetbrains.kotlin.plugin.compose", version.ref = "kotlin" }
```

```kotlin
plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.compose.compiler)
    // Do NOT apply org.jetbrains.kotlin.android under AGP 9
}

android {
    compileSdk = 36 // Match installed SDK from `android sdk list`
    defaultConfig {
        minSdk = 26 // Required by ML Kit GenAI Prompt API & Health Connect
        targetSdk = 36
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    buildFeatures { compose = true }
}

kotlin { jvmToolchain(17) }
```

### Health Connect Rationale Manifest Pattern (API <= 33 + API >= 34)

```xml
<queries>
    <package android:name="com.google.android.apps.healthdata" />
</queries>

<activity android:name=".PermissionsRationaleActivity" android:exported="true">
    <intent-filter>
        <action android:name="androidx.health.ACTION_SHOW_PERMISSIONS_RATIONALE" />
    </intent-filter>
</activity>

<activity-alias
    android:name="ViewPermissionUsageActivity"
    android:exported="true"
    android:targetActivity=".PermissionsRationaleActivity"
    android:permission="android.permission.START_VIEW_PERMISSION_USAGE">
    <intent-filter>
        <action android:name="android.intent.action.VIEW_PERMISSION_USAGE" />
        <category android:name="android.intent.category.HEALTH_PERMISSIONS" />
    </intent-filter>
</activity-alias>
```

### ML Kit GenAI Prompt API Safe Lifecycle Pattern

```kotlin
val model = Generation.getClient()
when (model.checkStatus()) {
    FeatureStatus.AVAILABLE -> {
        val response = model.generateContent(prompt)
        response.candidates.firstOrNull()?.text
    }
    FeatureStatus.DOWNLOADABLE -> model.download().collect { /* track DownloadStatus */ }
    FeatureStatus.DOWNLOADING, FeatureStatus.UNAVAILABLE -> { /* fallback */ }
}
// In ViewModel.onCleared(): model.close()
```

### Sleep Session & Interval Deduplication Pattern

When reading raw `SleepSessionRecord` intervals across multiple wearables/apps (`readRecords()`), sort by `(startTime, sourcePriority)` and merge overlapping `[startTime, endTime)` intervals (or keep the higher-priority `DataOrigin` for overlapping spans) before summing minutes—while relying on `aggregate(SleepSessionRecord.SLEEP_DURATION_TOTAL)` for system-level priority totals.
