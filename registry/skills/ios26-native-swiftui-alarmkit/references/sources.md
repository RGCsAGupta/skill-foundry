# Primary Sources & SDK Reference (`ios26-native-swiftui-alarmkit`)

Last verified: `2026-11-29` against Apple Developer Documentation and the iOS 26 SDK (`iPhoneOS` / `iPhoneSimulator`).

## 1. Official Primary Sources (Apple Developer Documentation)

1. **Observation (`@Observable`)**  
   https://developer.apple.com/documentation/observation
2. **Swift Charts (`BarMark`, `chartXSelection`)**  
   https://developer.apple.com/documentation/charts
3. **SwiftUI `sensoryFeedback(_:trigger:)` & `accessibilityReduceMotion`**  
   https://developer.apple.com/documentation/swiftui/view/sensoryfeedback(_:trigger:)  
   https://developer.apple.com/documentation/swiftui/environmentvalues/accessibilityreducemotion
4. **AlarmKit (`AlarmManager`, `Alarm`, `AlarmAttributes`, `AlarmPresentation`)**  
   https://developer.apple.com/documentation/alarmkit  
   https://developer.apple.com/documentation/alarmkit/alarmmanager
5. **UserNotifications (`UNNotificationInterruptionLevel.timeSensitive`, Critical Alerts)**  
   https://developer.apple.com/documentation/usernotifications/unnotificationinterruptionlevel  
   https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.developer.usernotifications.time-sensitive
6. **AVAudioSession (`AVAudioSession.Category.playback`, `interruptionNotification`)**  
   https://developer.apple.com/documentation/avfaudio/avaudiosession
7. **HealthKit (`HKCategoryValueSleepAnalysis`, `HKStatisticsCollectionQueryDescriptor`)**  
   https://developer.apple.com/documentation/healthkit/hkcategoryvaluesleepanalysis  
   https://developer.apple.com/documentation/healthkit/hkstatisticscollectionquerydescriptor
8. **FoundationModels (`SystemLanguageModel`, `LanguageModelSession`)**  
   https://developer.apple.com/documentation/foundationmodels  
   https://developer.apple.com/documentation/foundationmodels/systemlanguagemodel  
   https://developer.apple.com/documentation/foundationmodels/languagemodelsession
9. **CoreMotion (`CMPedometer`)**  
   https://developer.apple.com/documentation/coremotion/cmpedometer
10. **AuthenticationServices (`ASWebAuthenticationSession`), CryptoKit (`SHA256`), Keychain**  
    https://developer.apple.com/documentation/authenticationservices/aswebauthenticationsession  
    https://developer.apple.com/documentation/cryptokit/sha256  
    https://developer.apple.com/documentation/security/keychain_services
11. **WidgetKit (`WidgetCenter.shared.reloadAllTimelines()`) & App Groups**  
    https://developer.apple.com/documentation/widgetkit/widgetcenter
12. **XcodeGen (`project.yml` specification)**  
    https://github.com/yonaskolb/XcodeGen/blob/master/Docs/ProjectSpec.md

---

## 2. iOS 26 SDK-Verified Signatures & Patterns

### A. `AlarmKit` (from `AlarmKit.swiftinterface`, `@available(iOS 26.0, *)`)

```swift
#if canImport(AlarmKit)
import AlarmKit
import SwiftUI

@available(iOS 26.0, *)
struct CircadianMetadata: AlarmMetadata {
    let label: String
}

@available(iOS 26.0, *)
@MainActor
func scheduleWakeAlarm(id: UUID, hour: Int, minute: Int, label: String) async throws {
    let manager = AlarmManager.shared
    if manager.authorizationState != .authorized {
        let state = try await manager.requestAuthorization()
        guard state == .authorized else { throw CancellationError() }
    }

    let alert: AlarmPresentation.Alert
    if #available(iOS 26.1, *) {
        alert = AlarmPresentation.Alert(
            title: "\(label)",
            secondaryButton: AlarmButton(text: "Snooze", textColor: .white, systemImageName: "zzz"),
            secondaryButtonBehavior: .countdown
        )
    } else {
        alert = AlarmPresentation.Alert(
            title: "\(label)",
            stopButton: AlarmButton(text: "Stop", textColor: .white, systemImageName: "xmark")
        )
    }

    let attributes = AlarmAttributes(
        presentation: AlarmPresentation(alert: alert),
        metadata: CircadianMetadata(label: label),
        tintColor: .orange
    )
    let schedule = Alarm.Schedule.relative(
        .init(time: .init(hour: hour, minute: minute), repeats: .never)
    )
    let config = AlarmManager.AlarmConfiguration.alarm(
        schedule: schedule,
        attributes: attributes
    )
    _ = try await manager.schedule(id: id, configuration: config)
}
#endif
```

Key verified `AlarmManager` APIs:
- `AlarmManager.shared`
- `authorizationState: AuthorizationState` (`.notDetermined`, `.denied`, `.authorized`)
- `requestAuthorization() async throws -> AuthorizationState`
- `schedule<Metadata: AlarmMetadata>(id: UUID, configuration: AlarmConfiguration<Metadata>) async throws -> Alarm`
- `cancel(id:) throws`, `stop(id:) throws`, `pause(id:) throws`, `resume(id:) throws`, `countdown(id:) throws`
- `alarms: [Alarm] { get throws }`, `alarmUpdates`, `authorizationUpdates`

---

### B. `FoundationModels` (from `FoundationModels.swiftinterface`, `@available(iOS 26.0, *)`)

```swift
#if canImport(FoundationModels)
import FoundationModels

@available(iOS 26.0, *)
func generateCircadianTip(prompt: String, fallback: () -> String) async -> String {
    let model = SystemLanguageModel.default
    guard case .available = model.availability else {
        // .unavailable(.deviceNotEligible | .appleIntelligenceNotEnabled | .modelNotReady)
        return fallback()
    }
    let session = LanguageModelSession(
        instructions: "Provide concise, evidence-based sleep hygiene guidance."
    )
    guard !session.isResponding else { return fallback() }
    do {
        let response = try await session.respond(to: prompt)
        return response.content
    } catch {
        return fallback()
    }
}
#endif
```

Verified gotchas:
- `LanguageModelSession.Response<String>` exposes `.content`, **not** `.text`.
- Always check `SystemLanguageModel.default.availability` and provide a deterministic fallback (Simulator typically reports `.unavailable`).

---

### C. `HealthKit` Sleep Overlap Merging & Cumulative Steps

1. **Sleep stage deduplication**: Multiple devices/apps can write overlapping `HKCategorySample` records for `.asleepCore`, `.asleepDeep`, `.asleepREM`, `.asleepUnspecified`. Group intervals by stage (or rank by `sourceRevision.source`), sort by `startDate`, merge overlapping `[startDate, endDate]` intervals, then sum durations.
2. **Cumulative steps**: Use `HKStatisticsCollectionQueryDescriptor(predicate: .quantitySample(type: stepType, predicate: datePredicate), options: .cumulativeSum, anchorDate: startOfDay, intervalComponents: DateComponents(day: 1))` and read `statistics.sumQuantity()?.doubleValue(for: .count())`.

---

### D. `xcodegen` `project.yml` Baseline

```yaml
name: CircadianApp
options:
  bundleIdPrefix: com.example
  deploymentTarget:
    iOS: "17.0"
settings:
  base:
    SWIFT_VERSION: "6.0"
    SWIFT_STRICT_CONCURRENCY: complete
targets:
  CircadianApp:
    type: application
    platform: iOS
    sources: [Sources/App]
    entitlements:
      path: Sources/App/CircadianApp.entitlements
      properties:
        com.apple.developer.healthkit: true
        com.apple.developer.usernotifications.time-sensitive: true
        com.apple.security.application-groups:
          - group.com.example.CircadianApp
    info:
      path: Sources/App/Info.plist
      properties:
        NSAlarmKitUsageDescription: "Schedules wake-up alarms."
        NSHealthShareUsageDescription: "Reads sleep, HRV, resting heart rate, and steps."
        NSMotionUsageDescription: "Tracks live step cadence."
  CircadianAppTests:
    type: bundle.unit-test
    platform: iOS
    sources: [Sources/Tests]
    dependencies:
      - target: CircadianApp
schemes:
  CircadianApp:
    build:
      targets:
        CircadianApp: all
        CircadianAppTests: [test]
    test:
      targets:
        - CircadianAppTests
```
