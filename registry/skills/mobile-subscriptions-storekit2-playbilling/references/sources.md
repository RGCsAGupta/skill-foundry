# Primary Sources & Implementation Reference

Last verified: `2026-11-29`

## 1. Official Primary-Source Citations

### Apple StoreKit 2 & App Store Policy
1. **StoreKit In-App Purchase Overview** — Apple Developer Documentation  
   https://developer.apple.com/documentation/storekit/in-app_purchase
2. **`Product.products(for:)`** — Fetch localized App Store products  
   https://developer.apple.com/documentation/storekit/product/products(for:)
3. **`Product.purchase(options:)`** — Initiate purchases & handle `.success`, `.pending`, `.userCancelled`  
   https://developer.apple.com/documentation/storekit/product/purchase(options:)
4. **`VerificationResult`** — On-device JWS cryptographic verification (`.verified` / `.unverified`)  
   https://developer.apple.com/documentation/storekit/verificationresult
5. **`Transaction.currentEntitlements`** — Active entitlements sequence (subscribed, in-grace-period, non-consumables)  
   https://developer.apple.com/documentation/storekit/transaction/currententitlements
6. **`Transaction.updates`** — Continuous background listener for renewals, Ask to Buy, revocations, external purchases  
   https://developer.apple.com/documentation/storekit/transaction/updates
7. **`Transaction.finish()`** — Mark delivered transaction complete  
   https://developer.apple.com/documentation/storekit/transaction/finish()
8. **`AppStore.sync()`** — Explicit user-triggered Restore Purchases sync  
   https://developer.apple.com/documentation/storekit/appstore/sync()
9. **SwiftUI `.manageSubscriptionsSheet(isPresented:)`** — In-app subscription management sheet  
   https://developer.apple.com/documentation/swiftui/view/managesubscriptionssheet(ispresented:)
10. **Setting Up StoreKit Testing in Xcode (`.storekit`)** — Local testing of renewals, upgrades, and refunds  
    https://developer.apple.com/documentation/xcode/setting-up-storekit-testing-in-xcode
11. **App Store Review Guidelines — 3.1.2 Subscriptions** — Mandatory paywall & metadata disclosures  
    https://developer.apple.com/app-store/review/guidelines/#subscriptions
12. **App Store Server Notifications v2** — Optional server-side webhook upgrade path  
    https://developer.apple.com/documentation/appstoreservernotifications

### Google Play Billing Library v7 & Play Policy
13. **Integrate the Google Play Billing Library** — Connection lifecycle, `queryProductDetailsAsync`, `launchBillingFlow`, `acknowledgePurchase`, `queryPurchasesAsync`  
    https://developer.android.com/google/play/billing/integrate
14. **Migrate to Google Play Billing Library 7** — `PendingPurchasesParams`, `ReplacementMode` (removal of `ProrationMode`), API migrations  
    https://developer.android.com/google/play/billing/migrate-gpblv7
15. **Google Play Billing Library Release Notes** — v7.x capabilities (`enablePrepaidPlans`, installment plans, `PendingPurchaseUpdate`)  
    https://developer.android.com/google/play/billing/release-notes
16. **Add Subscription-Specific Features** — Base plans, `subscriptionOfferDetails`, `offerToken`, upgrades/downgrades  
    https://developer.android.com/google/play/billing/subscriptions
17. **Subscription Lifecycle Management** — Grace period, account hold, pause, pending states, renewals  
    https://developer.android.com/google/play/billing/lifecycle/subscriptions
18. **Handle `BillingResult` Response Codes & Retry Guidance** — Exponential backoff on disconnects and transient errors  
    https://developer.android.com/google/play/billing/errors
19. **Test Your Google Play Billing Library Integration** — License testers, accelerated test renewal intervals  
    https://developer.android.com/google/play/billing/test
20. **Real-Time Developer Notifications (RTDN) Reference** — Optional Cloud Pub/Sub server webhook upgrade path  
    https://developer.android.com/google/play/billing/rtdn-reference
21. **Fight Fraud and Abuse (Billing Security)** — Client vs. server validation considerations  
    https://developer.android.com/google/play/billing/security
22. **Play Console Help: Payments Policy**  
    https://support.google.com/googleplay/android-developer/answer/9858738
23. **Play Console Help: Create and Manage Subscriptions (Disclosures)**  
    https://support.google.com/googleplay/android-developer/answer/140504

---

## 2. Reference Implementation Patterns

### A. Deterministic Entitlement Resolver (Platform-Agnostic)

```swift
// iOS (Swift)
public struct EntitlementSnapshot: Equatable, Sendable {
    public let hasVerifiedStoreSubscription: Bool
    public let debugOverride: Bool
    public let isDebugBuild: Bool

    public var isEntitled: Bool {
        hasVerifiedStoreSubscription || (isDebugBuild && debugOverride)
    }
}
```

```kotlin
// Android (Kotlin)
data class EntitlementSnapshot(
    val hasVerifiedStoreSubscription: Boolean,
    val debugOverride: Boolean = false,
    val isDebugBuild: Boolean = BuildConfig.DEBUG,
) {
    val isEntitled: Boolean
        get() = hasVerifiedStoreSubscription || (isDebugBuild && debugOverride)
}
```

Inject `isDebugBuild` as a constructor/parameter value so unit tests can assert that `EntitlementSnapshot(hasVerifiedStoreSubscription = false, debugOverride = true, isDebugBuild = false).isEntitled == false`.

---

### B. iOS StoreKit 2 Core Pattern

```swift
import StoreKit

enum StoreError: Error { case failedVerification }

@MainActor
final class StoreKitSubscriptionManager: ObservableObject {
    @Published private(set) var products: [Product] = []
    @Published private(set) var activeProductIDs: Set<String> = []
    @Published private(set) var isPurchasePending = false

    private let productIDs: [String]
    private var updatesTask: Task<Void, Never>?

    init(productIDs: [String]) {
        self.productIDs = productIDs
        self.updatesTask = listenForTransactionUpdates()
    }

    deinit { updatesTask?.cancel() }

    private func listenForTransactionUpdates() -> Task<Void, Never> {
        Task(priority: .background) { [weak self] in
            for await verification in Transaction.updates {
                guard let self else { return }
                if let transaction = try? self.checkVerified(verification) {
                    await self.refreshEntitlements()
                    await transaction.finish()
                }
            }
        }
    }

    func loadProducts() async throws {
        products = try await Product.products(for: productIDs)
            .sorted { $0.price < $1.price }
    }

    func purchase(_ product: Product) async throws {
        let result = try await product.purchase()
        switch result {
        case .success(let verification):
            let transaction = try checkVerified(verification)
            isPurchasePending = false
            await refreshEntitlements()
            await transaction.finish()
        case .pending:
            isPurchasePending = true
        case .userCancelled:
            break
        @unknown default:
            break
        }
    }

    func refreshEntitlements() async {
        var entitled: Set<String> = []
        let now = Date()
        for await verification in Transaction.currentEntitlements {
            guard let tx = try? checkVerified(verification) else { continue }
            guard tx.revocationDate == nil, !tx.isUpgraded else { continue }
            if let expiry = tx.expirationDate, expiry <= now { continue }
            entitled.insert(tx.productID)
        }
        activeProductIDs = entitled
    }

    func restorePurchases() async throws {
        try await AppStore.sync()
        await refreshEntitlements()
    }

    nonisolated private func checkVerified<T>(_ result: VerificationResult<T>) throws -> T {
        switch result {
        case .verified(let safe): return safe
        case .unverified: throw StoreError.failedVerification
        }
    }
}
```

---

### C. Android Google Play Billing Library v7 Core Pattern

```kotlin
// build.gradle.kts:
// implementation("com.android.billingclient:billing-ktx:7.1.1")

class PlayBillingManager(
    context: Context,
    private val subscriptionProductIds: Set<String>,
    private val scope: CoroutineScope,
    private val onEntitlementChanged: (Boolean) -> Unit,
    private val onPendingChanged: (Boolean) -> Unit,
) : PurchasesUpdatedListener, BillingClientStateListener {

    private var reconnectDelayMs = 1_000L
    private val maxReconnectDelayMs = 32_000L

    private val billingClient: BillingClient = BillingClient.newBuilder(context.applicationContext)
        .setListener(this)
        .enablePendingPurchases(
            PendingPurchasesParams.newBuilder()
                .enableOneTimeProducts()
                .enablePrepaidPlans() // Safe only because PENDING never unlocks entitlement
                .build()
        )
        .build()

    fun start() {
        if (!billingClient.isReady) {
            billingClient.startConnection(this)
        }
    }

    override fun onBillingSetupFinished(result: BillingResult) {
        if (result.responseCode == BillingClient.BillingResponseCode.OK) {
            reconnectDelayMs = 1_000L
            refreshEntitlements()
        } else {
            scheduleReconnect()
        }
    }

    override fun onBillingServiceDisconnected() {
        scheduleReconnect()
    }

    private fun scheduleReconnect() {
        scope.launch {
            delay(reconnectDelayMs)
            reconnectDelayMs = (reconnectDelayMs * 2).coerceAtMost(maxReconnectDelayMs)
            if (!billingClient.isReady) billingClient.startConnection(this@PlayBillingManager)
        }
    }

    fun querySubscriptions(onResult: (List<ProductDetails>) -> Unit) {
        val products = subscriptionProductIds.map { id ->
            QueryProductDetailsParams.Product.newBuilder()
                .setProductId(id)
                .setProductType(BillingClient.ProductType.SUBS)
                .build()
        }
        val params = QueryProductDetailsParams.newBuilder().setProductList(products).build()
        billingClient.queryProductDetailsAsync(params) { billingResult, list ->
            if (billingResult.responseCode == BillingClient.BillingResponseCode.OK) {
                onResult(list)
            }
        }
    }

    fun launchPurchase(activity: Activity, productDetails: ProductDetails, offerToken: String): BillingResult {
        val productParams = BillingFlowParams.ProductDetailsParams.newBuilder()
            .setProductDetails(productDetails)
            .setOfferToken(offerToken)
            .build()
        val flowParams = BillingFlowParams.newBuilder()
            .setProductDetailsParamsList(listOf(productParams))
            .build()
        return billingClient.launchBillingFlow(activity, flowParams)
    }

    override fun onPurchasesUpdated(result: BillingResult, purchases: MutableList<Purchase>?) {
        if (result.responseCode == BillingClient.BillingResponseCode.OK && purchases != null) {
            reconcilePurchases(purchases)
        } else if (result.responseCode == BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED) {
            refreshEntitlements()
        }
    }

    fun refreshEntitlements() {
        if (!billingClient.isReady) return
        val params = QueryPurchasesParams.newBuilder()
            .setProductType(BillingClient.ProductType.SUBS)
            .build()
        billingClient.queryPurchasesAsync(params) { result, purchases ->
            if (result.responseCode == BillingClient.BillingResponseCode.OK) {
                reconcilePurchases(purchases)
            }
        }
    }

    private fun reconcilePurchases(purchases: List<Purchase>) {
        var hasActive = false
        var hasPending = false
        for (purchase in purchases) {
            val matchesSku = purchase.products.any { it in subscriptionProductIds }
            if (!matchesSku) continue
            when (purchase.purchaseState) {
                Purchase.PurchaseState.PURCHASED -> {
                    hasActive = true
                    if (!purchase.isAcknowledged) {
                        acknowledgeWithRetry(purchase.purchaseToken)
                    }
                }
                Purchase.PurchaseState.PENDING -> hasPending = true
                else -> Unit
            }
        }
        onPendingChanged(hasPending)
        onEntitlementChanged(hasActive)
    }

    private fun acknowledgeWithRetry(purchaseToken: String, attempt: Int = 0) {
        val params = AcknowledgePurchaseParams.newBuilder()
            .setPurchaseToken(purchaseToken)
            .build()
        billingClient.acknowledgePurchase(params) { result ->
            if (result.responseCode != BillingClient.BillingResponseCode.OK && attempt < 4) {
                scope.launch {
                    delay(1_000L shl attempt)
                    acknowledgeWithRetry(purchaseToken, attempt + 1)
                }
            }
        }
    }
}
```

---

## 3. When to Upgrade to Server-Side Verification & Webhooks

Client-verified entitlements are sufficient for local device-bound features (e.g., removing ads, unlocking on-device tools). Upgrade to backend receipt verification when any of these apply:
1. **Cross-platform entitlements** (user subscribes on iOS and signs in on Android or Web).
2. **High variable backend cost per subscriber** (LLM/API quotas, cloud storage) requiring server-enforced authorization.
3. **Subscription analytics, churn recovery, or dunning** independent of app opens.

**Upgrade Path:**
- **iOS:** Verify signed JWS payloads / App Store Server API and consume **App Store Server Notifications v2** (`SUBSCRIBED`, `DID_RENEW`, `DID_CHANGE_RENEWAL_STATUS`, `EXPIRED`, `REVOKE`, `GRACE_PERIOD_EXPIRED`).
- **Android:** Validate `purchaseToken` via Google Play Developer API (`purchases.subscriptionsv2.get`), acknowledge server-side, and subscribe to **RTDN via Google Cloud Pub/Sub** (`SUBSCRIPTION_PURCHASED`, `SUBSCRIPTION_RENEWED`, `SUBSCRIPTION_ON_HOLD`, `SUBSCRIPTION_IN_GRACE_PERIOD`, `SUBSCRIPTION_CANCELED`, `SUBSCRIPTION_REVOKED`, `SUBSCRIPTION_EXPIRED`).
