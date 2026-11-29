---
name: mobile-subscriptions-storekit2-playbilling
description: Integrate production auto-renewable subscriptions across native iOS (StoreKit 2 / SwiftUI) and Android (Google Play Billing Library v7 / Kotlin Compose) wired to a deterministic client-verified entitlement state with store policy compliance and release gating. Use when adding or auditing native mobile subscriptions, paywalls, restore flows, or entitlement resolvers without requiring a backend receipt server. Do not use for web Stripe checkout or pure server-side billing ledgers.
license: MIT
metadata:
  version: "1.0.0"
  tags: [ios, android, storekit2, play-billing, subscriptions, swiftui, jetpack-compose, mobile]
---

# Mobile Subscriptions (StoreKit 2 + Play Billing v7)

End-to-end blueprint for native auto-renewable subscriptions on iOS and Android using client-verified entitlements, clean testable interfaces, and strict Release gating. See `references/sources.md` for code templates, policy checklists, server-webhook upgrade triggers, and primary-source citations.

## 1. Architecture & Deterministic Entitlements

1. **Define a store-agnostic interface** (`SubscriptionBillingClient` / `BillingRepository`) exposing:
   - `products`: localized plans (ID, title, formatted price, billing period, offer token/intro offer).
   - `entitlementState`: `Active(productId, expiry?)`, `Pending`, `Inactive`.
   - `purchase(plan)`, `restore()`, `refreshEntitlements()`, and `manageSubscriptions()`.
2. **Compute effective entitlement deterministically**:
   ```text
   effectiveEntitlement = hasVerifiedStoreSubscription || (isDebugBuild && debugOverride)
   ```
   - Guard any debug override at compile time (`#if DEBUG` on iOS, `BuildConfig.DEBUG` on Android). Never expose or read debug overrides in Release builds.
   - Treat `Pending` (Ask to Buy, delayed bank/cash prepaid payment) as **not entitled** until verified `PURCHASED` / `.verified`.
   - Treat StoreKit `inGracePeriod` / Play grace-period active purchases as entitled while the store reports them active; revoke immediately on refund/revocation or expiry.
3. **Zero-backend baseline vs. server upgrade**:
   - StoreKit 2 (on-device JWS cryptographic verification) and Play Billing `queryPurchasesAsync` are sufficient for single-platform, device-account entitlements (e.g. ad-free or local pro features).
   - Upgrade to server verification + **App Store Server Notifications v2** and **Google Play RTDN (Cloud Pub/Sub)** when you need cross-platform entitlements (iOS ↔ Android ↔ Web), user-account binding, or high-cost server quota gating.

## 2. iOS StoreKit 2 Workflow (SwiftUI)

1. **Start background transaction listener at app launch** (root `App` / singleton init, before paywall opens):
   - Spawn a long-lived `Task` iterating `Transaction.updates`.
   - Verify every `VerificationResult` via a shared `checkVerified(_:)` helper (switch `.verified` / `.unverified`).
   - Update entitlement state, then call `await transaction.finish()`. Never finish before updating state.
2. **Fetch catalog**: Call `Product.products(for: productIDs)` and cache localized `Product` objects (`displayPrice`, `subscription?.subscriptionPeriod`).
3. **Purchase flow**: Call `try await product.purchase()` and handle all four outcomes:
   - `.success(let verification)`: verify via `checkVerified`, refresh entitlements, `await transaction.finish()`.
   - `.pending`: show pending notice; do **not** unlock; `Transaction.updates` delivers completion later.
   - `.userCancelled` / `@unknown default`: return cleanly with no error banner.
4. **Refresh entitlements on launch & foreground**:
   - Iterate `Transaction.currentEntitlements`. Verify each result; grant active entitlement only when `revocationDate == nil`, `!isUpgraded`, and (`expirationDate == nil || expirationDate > Date()`).
5. **Restore & Manage UI**:
   - Bind an explicit **Restore Purchases** button to `try await AppStore.sync()` followed by entitlement refresh. Never call `AppStore.sync()` automatically at launch (it prompts for Apple ID auth).
   - Present cancellation/plan switching via `.manageSubscriptionsSheet(isPresented:)` (SwiftUI) or `AppStore.showManageSubscriptions(in:)`.
6. **Local Xcode Testing**:
   - Create a `.storekit` Configuration file matching App Store Connect product/group IDs, attach it under **Scheme > Run > Options > StoreKit Configuration**, and test renewals, upgrades (`isUpgraded`), and refunds (`revocationDate`) via **Debug > StoreKit > Manage Transactions**.

## 3. Android Google Play Billing Library v7 Workflow (Kotlin Compose)

1. **Initialize `BillingClient` (v7 API)**:
   - Use `com.android.billingclient:billing-ktx:7.x.x` (v7 removed legacy `ProrationMode` in favor of `SubscriptionUpdateParams.ReplacementMode` and deprecated no-arg `enablePendingPurchases()`).
   - Configure `PendingPurchasesParams.newBuilder().enableOneTimeProducts()` (add `.enablePrepaidPlans()` only if offering prepaid plans, and ensure `PENDING` never unlocks access).
2. **Manage connection lifecycle & retries**:
   - Connect via `startConnection(BillingClientStateListener)`. On `onBillingServiceDisconnected()` or transient setup failure, reconnect with **capped exponential backoff** (e.g., 1s -> 2s -> ... -> 32s).
   - On `SERVICE_UNAVAILABLE` or `SERVICE_TIMEOUT` during API calls, retry the specific operation with backoff rather than tearing down the client.
3. **Query plans & launch purchase flow**:
   - Call `queryProductDetailsAsync` with `BillingClient.ProductType.SUBS`.
   - Select the eligible `ProductDetails.SubscriptionOfferDetails` entry and extract its non-empty `offerToken`.
   - Pass `ProductDetails` + `offerToken` into `BillingFlowParams.ProductDetailsParams`, then call `launchBillingFlow(activity, params)`.
4. **Process purchases & acknowledge within 3 days**:
   - Handle `PurchasesUpdatedListener.onPurchasesUpdated(...)`:
     - Only grant entitlement when `purchase.purchaseState == Purchase.PurchaseState.PURCHASED` and product ID matches an active SKU.
     - If `!purchase.isAcknowledged`, call `acknowledgePurchase(AcknowledgePurchaseParams)` immediately (with background retry on transient errors). **Unacknowledged purchases are auto-refunded and revoked by Google Play after 3 days.**
     - If `PurchaseState.PENDING`, inform the user payment is pending and do not unlock.
5. **Sync & Restore on launch and `ON_RESUME`**:
   - Call `queryPurchasesAsync(ProductType.SUBS)` on startup, activity resume, and explicit Restore button tap. Reconcile active purchases and acknowledge any unacknowledged `PURCHASED` items missed during a crash/interruption.
   - Deep-link **Manage Subscription** to Google Play's subscription center (`https://play.google.com/store/account/subscriptions?sku=<productId>&package=<packageName>`).

## 4. Store Policy Compliance Gate

Before submitting builds, verify both platforms satisfy mandatory disclosures:
- **Apple App Store Review Guideline 3.1.2**: Paywall displays subscription title, billing length, full price (and post-trial price if any), auto-renewal/cancellation terms, clickable **Privacy Policy** and **Terms of Use (EULA)** links, plus a working **Restore Purchases** button. App Store Connect metadata also includes Privacy Policy URL and EULA link.
- **Google Play Subscriptions Policy**: Paywall prominently displays exact recurring price, billing frequency, and auto-renewal terms without obscuring the full billed amount behind a smaller per-month breakdown.

## 5. Verification Gate

Run all checks before declaring subscription integration complete:
- [ ] **Unit tests pass** using a fake `SubscriptionBillingClient` covering: active entitlement, expired/revoked removal, `PENDING` non-unlock, restore, and Release build ignoring any debug override.
- [ ] **iOS StoreKit local tests pass**: purchase, renewal, upgrade (`isUpgraded`), refund (`revocationDate`), app relaunch entitlement persistence, and Restore button via Xcode `.storekit` config.
- [ ] **Android Billing verification passes**: `BillingClient` v7 compiles with `PendingPurchasesParams`, `offerToken` passed to `launchBillingFlow`, `acknowledgePurchase` verified on test purchase (License Testing), and `queryPurchasesAsync` restores on resume.
- [ ] **Release hygiene audit**: Confirm zero hardcoded test/debug unlocks reachable in Release builds (`#if DEBUG` / `BuildConfig.DEBUG` only) and zero secret keys in client binaries.

## 6. Failure Modes to Avoid

- **Forgetting `acknowledgePurchase` on Android**: Subscriptions appear to work in quick smoke tests, then silently auto-refund after 3 days in production.
- **Launching `Transaction.updates` only inside the paywall**: Misses Ask to Buy approvals, renewals, external redemptions, and Family Sharing revocations at app launch.
- **Calling `AppStore.sync()` at app startup**: Triggers unexpected Apple ID password prompts on every launch and risks App Review rejection.
- **Unlocking on `PurchaseState.PENDING`**: Grants free access to abandoned cash/bank-transfer transactions.
- **Skipping `revocationDate` / `isUpgraded` checks**: Leaves refunded or superseded subscriptions active in local state.
- **Shipping an ungated debug entitlement toggle**: Lets Release users bypass paywalls permanently.
