---
name: ios26-native-swiftui-alarmkit
description: Build and test 100% native iOS 17+/iOS 26 SwiftUI apps (using xcodegen and xcodebuild CLI) for health, circadian, and alarm products using Swift 6, AlarmKit, HealthKit, FoundationModels, CoreMotion, ASWebAuthenticationSession PKCE, and WidgetKit. Use when scaffolding, implementing, or verifying native iOS health/alarm features without third-party SDKs. Do not use for React Native/Flutter wrappers, watchOS-only targets, or macOS AppKit apps.
license: MIT
metadata:
  version: "1.0.0"
  tags: [ios, ios26, swiftui, swift6, alarmkit, healthkit, foundationmodels, coremotion, widgetkit, xcodegen]
---

# iOS 17+/26 Native SwiftUI, AlarmKit & Health Architecture

Blueprint for production native iOS 17+ / iOS 26 SwiftUI health, circadian, and alarm apps built with `xcodegen` + `xcodebuild`. See `references/sources.md` for SDK-verified API signatures, `project.yml` templates, and Apple primary-source citations.

## 1. SwiftUI & Swift 6 UI Architecture

1. **State & Concurrency**: Use `@Observable` (`Observation`) classes isolated to `@MainActor` for view state; enforce `SWIFT_VERSION: "6.0"` and `SWIFT_STRICT_CONCURRENCY: complete` with `Sendable` domain models.
2. **Navigation & Visualization**: Structure root flows with `TabView` + value-based `NavigationStack` (`navigationDestination(for:)`). Render circadian/health series using `Swift Charts` (`BarMark`, `.chartXSelection(value:)`, `.accessibilityChartDescriptor`).
3. **Ergonomics & Accessibility (WCAG 2.2 AA)**:
   - Use Dynamic Type semantic text styles (`.body`, `.headline`) without fixed-height clipping.
   - Gate decorative motion with `@Environment(\.accessibilityReduceMotion)` (`.animation(reduceMotion ? nil : .snappy, value: state)`).
   - Enforce `>= 44x44pt` hit targets (`.frame(minWidth: 44, minHeight: 44)` + `.contentShape(Rectangle())`) and >= 4.5:1 text contrast.
   - Trigger haptics declaratively via `.sensoryFeedback(.selection, trigger: selectedValue)`.

## 2. Alarms & Fallback Scheduling (`AlarmKit` + `UserNotifications`)

1. **Dual-Guard Native `AlarmKit` (iOS 26+)**:
   - Declare `NSAlarmKitUsageDescription` in `Info.plist`.
   - Wrap imports/calls in `#if canImport(AlarmKit)` and `if #available(iOS 26.0, *)`.
   - Request/observe permission via `AlarmManager.shared.authorizationState`, `try await requestAuthorization()`, and `authorizationUpdates`.
   - Define `struct Metadata: AlarmMetadata` (`Codable, Hashable, Sendable`), build `AlarmAttributes(presentation:metadata:tintColor:)`, and schedule via `AlarmManager.shared.schedule(id:configuration:)` using `.alarm(schedule:attributes:stopIntent:secondaryIntent:sound:)`.
   - Handle `AlarmPresentation.Alert` availability: iOS 26.1+ deprecates `stopButton:` (`Alert(title:secondaryButton:secondaryButtonBehavior:)`); keep `#available(iOS 26.1, *)` if supporting iOS 26.0.
2. **Graceful Fallback (`< iOS 26` or `.denied`)**:
   - Enable `com.apple.developer.usernotifications.time-sensitive` entitlement; schedule `UNCalendarNotificationTrigger` with `content.interruptionLevel = .timeSensitive`.
   - Never rely on `.critical` unless Apple approves `com.apple.developer.usernotifications.critical-alerts`.
   - For active foreground/audio chimes, configure `AVAudioSession.sharedInstance().setCategory(.playback, ...)` and observe `AVAudioSession.interruptionNotification`.

## 3. On-Device Health, AI, Motion, Auth & Widgets

1. **HealthKit (`HealthKit`)**:
   - Add `NSHealthShareUsageDescription` and HealthKit entitlement; check `HKHealthStore.isHealthDataAvailable()` before requesting authorization.
   - Read sleep stages via `HKCategoryValueSleepAnalysis` (`.asleepCore`, `.asleepDeep`, `.asleepREM`, `.asleepUnspecified`; never deprecated `.asleep`). **Merge overlapping intervals per stage** across sources before summing durations.
   - Query `.heartRateVariabilitySDNN`, `.restingHeartRate`, and `.stepCount`; use `HKStatisticsCollectionQueryDescriptor` (`.cumulativeSum`) so HealthKit deduplicates multi-device steps automatically.
2. **On-Device Intelligence (`FoundationModels`, iOS 26+)**:
   - Guard with `#if canImport(FoundationModels)` + `#available(iOS 26.0, *)`.
   - Switch on `SystemLanguageModel.default.availability` (`.available` vs `.unavailable(.deviceNotEligible | .appleIntelligenceNotEnabled | .modelNotReady)`).
   - Instantiate `LanguageModelSession(instructions:)`, check `!session.isResponding`, call `let res = try await session.respond(to: prompt)`, and read `res.content` (not `.text`). Always provide a deterministic heuristic fallback when unavailable or on error (including Simulator runs).
3. **Live Motion (`CoreMotion`)**:
   - Add `NSMotionUsageDescription`; check `CMPedometer.isStepCountingAvailable()` before `startUpdates(from:withHandler:)`, and always call `stopUpdates()` on teardown.
4. **OAuth2 PKCE + Keychain**:
   - Generate 32-byte `SecRandomCopyBytes` verifier -> `CryptoKit` `SHA256.hash` base64url challenge + CSRF `state`.
   - Launch `ASWebAuthenticationSession` with `prefersEphemeralWebBrowserSession = true`; validate returned `state`.
   - Persist tokens in Keychain (`SecItemAdd`/`SecItemCopyMatching`/`SecItemUpdate` with `kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly`), never `UserDefaults`.
5. **WidgetKit Snapshots**:
   - Write lightweight `Codable` state to App Group `UserDefaults(suiteName: "group.<bundle>")` (or shared container file), then call `WidgetCenter.shared.reloadAllTimelines()` (or `reloadTimelines(ofKind:)`).

## 4. `xcodegen` + `xcodebuild` CLI Workflow

1. Author `project.yml` with `deploymentTarget.iOS: "17.0"`, `SWIFT_VERSION: "6.0"`, `SWIFT_STRICT_CONCURRENCY: complete`, app target (`type: application`), unit test target (`type: bundle.unit-test` depending on app target), and `scheme.testTargets`.
2. Generate and test from CLI:
   ```bash
   xcodegen generate
   xcodebuild test \
     -project App.xcodeproj \
     -scheme App \
     -destination 'platform=iOS Simulator,name=iPhone 16 Pro,OS=latest' \
     -quiet
   ```

## 5. Failure Modes & Verification Gate

- **Avoid**: Missing `Info.plist` privacy keys (`NSAlarmKitUsageDescription`, `NSHealthShareUsageDescription`, `NSMotionUsageDescription`) which crash on first call; summing raw `HKCategorySample` sleep durations without overlap merging; using `FoundationModels` without a deterministic fallback; circular test target dependencies in `project.yml`.
- **Gate before completion**:
  - [ ] `xcodegen generate` succeeds with zero warnings on scheme/target wiring.
  - [ ] `xcodebuild test` passes all unit/UI tests under `SWIFT_STRICT_CONCURRENCY: complete`.
  - [ ] `AlarmKit`, `FoundationModels`, `HealthKit`, and `CMPedometer` all degrade gracefully on iOS < 26, denied permissions, and iOS Simulator.
  - [ ] Dynamic Type, Reduce Motion, and `>= 44pt` touch targets verified across primary screens.
