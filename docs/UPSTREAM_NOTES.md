# Notes for Cromite

Kromite is a fork of [Cromite](https://github.com/uazo/cromite) by uazo, itself the successor of Bromite.
This page lists what we found while rebasing the Cromite patches from Chromium 153.0.8010.37 to
159.0.8154.59, in case it is useful upstream. All the patches mentioned here use the same license as
Cromite's (GPL-2.0-or-later) and can be reused or merged freely.

## Bugs already present in Cromite 153

### `DATA_TYPE_SKIP_SSL_HOST_STATE` has the same value as `DATA_TYPE_HISTORY`

- **Patch:** `Add-setting-to-clear-data-on-exit.patch`.
- **Cause:** `content::BrowsingDataRemover::DATA_TYPE_SKIP_SSL_HOST_STATE = 1 << 28`, which is also
  `DATA_TYPE_EMBEDDER_BEGIN`, the first embedder type: `chrome_browsing_data_remover::DATA_TYPE_HISTORY`.
- **Effects:**
  - every removal that includes history is also read as "skip the SSL host state", so certificate
    exceptions are not cleared when history is cleared;
  - the bounce tracking mitigation purge adds this flag (`content/browser/btm/btm_service_impl.cc`), so it
    also requests a history deletion for the sites it purges. The exact runtime scope is not confirmed yet.
- **Fix:** `Kromite-Fix-SKIP_SSL_HOST_STATE-data-type-bit.patch` moves the flag to `DataType{1} << 63`,
  outside the content bits (0 to 27) and the chrome bits (28 to 46). Its three users refer to it by name.

### Text metrics that do not get the `measureText()` noise

- `canvas.shapeText()` and the extended methods of `TextMetrics` (ExtendedTextMetrics, available through
  an origin trial) return glyph metrics without the noise that `Multiple-fingerprinting-mitigations.patch`
  applies to `measureText()`.
- **Fix:** `Kromite-Add-noise-to-shapeText.patch` applies the same per-document noise factor, behind the
  same runtime feature and flag. The values used for drawing are not scaled.
- **Not fixed yet:** in an `OffscreenCanvas` inside a worker, neither `measureText()` nor `shapeText()` is
  noised, because there is no document and so no noise factor.

### Null pointer dereference with the `google-chrome:` / `chromium:` schemes (desktop)

- **Patch:** `Cromite-Branding.patch`, in `ChromeContentBrowserClient::HandleExternalProtocol`
  (`chrome/browser/chrome_content_browser_client.cc`).
- **Cause:** the condition `if (initiator_document)` is replaced with `if ((true))`, but the block still calls
  `initiator_document->GetProcess()`. When such a URL comes from the operating system (command line or
  another application), there is no initiator document, so the browser process dereferences a null pointer.
- **Fix:** `Kromite-Fix-crash-on-direct-launch-schemes.patch` keeps rejecting the navigation, and only
  reports the bad message when there is an initiator document.

## Porting notes for Chromium 159

- `base::Feature` must now keep the same memory layout as its Rust counterpart, so
  `Add-cromite-flags-support.patch` keeps the Cromite marks in a registry instead of in the struct.
- Two features that carried Cromite protections were removed upstream and are restored by the rebased patches:
  - `kThirdPartyPartitionedStorageAllowedByDefault` (`Partitioning-all-cookies-by-top-frame-domain.patch`):
    upstream hard-coded "allowed"; without it, partitioned third-party storage would be allowed when
    third-party cookies are blocked;
  - `kOptimizationGuideOnDeviceModel` (`Disable-all-predictors-code.patch`).
- Feature overrides dropped because the feature no longer exists: `kAdaptiveButtonInTopToolbarCustomizationV2`,
  `kExperimentsForAgsa`, `kFledge`, `kPreloadingHeuristicsMLModel`, `kShowRelatedWebsiteSetsPermissionGrants`,
  `kMediaDeviceIdPartitioning` (per-origin salt is now always on).
- `TabHelpers::AttachTabHelpers` is gone: the eyeo element hiding observer is registered in the two
  `TabFeatures`, and `Kromite-Adblock-element-hiding-on-non-tab-contents.patch` restores the 153 coverage
  (thin webview, prerender in a new tab, NoStatePrefetch).
- New Google integrations on Android, neutralized in the spirit of `Remove-binary-blob-integrations.patch`:
  `Kromite-Remove-Firebase-Cloud-Messaging.patch`, `Kromite-Remove-Play-In-App-Updates.patch`,
  `Kromite-Remove-GMS-from-WebAuthn.patch`, `Kromite-Remove-ML-Kit.patch`.
- Upstream "Universal Opt-Out" (its own GPC mechanism, with a local history of countries) is disabled by
  `Kromite-Disable-Universal-Opt-Out.patch`; Cromite's GPC does not depend on it.
- `Use-list-mode-for-tab-switcher.patch` was dropped: the list mode infrastructure was removed upstream.
- New web platform surfaces that Chromium 159 ships as `stable` are turned off again, each with a flag to turn
  them back on: `Kromite-Disable-HTML-in-canvas.patch`, `Kromite-Disable-web-install-API.patch`,
  `Kromite-Disable-WebRTC-diagnostic-logging.patch`, `Kromite-Disable-digital-credentials-creation.patch`.
  Note: overriding the `base::Feature` to disabled is not enough for a runtime feature whose status is
  `stable` in `runtime_enabled_features.json5`; the Blink flag only follows the `base::Feature` when it is
  enabled or overridden, so the json5 status has to go back to its 153 value.
- `kThrottleOffscreenCanvasTo60Hz` (new in 159, disabled upstream) is enabled by
  `Kromite-Throttle-offscreen-canvas-to-60Hz.patch`, in line with `Set-the-screen-frame-rate-to-60-Hz.patch`.
- `crypto/signature_verifier.h` was removed upstream. In `eyeo-133.0.6943.49-base.patch`, the sitekey check
  now uses `crypto::keypair::PublicKey::FromSubjectPublicKeyInfo()` and `crypto::sign::Verify()`. `Verify()`
  CHECKs that the key type matches the signature kind and the sitekey comes from the network, so a non-RSA key
  is rejected first (`IsRsa()`), as `VerifyInit()` used to return `false`; without that test a page could crash
  the browser.
- `theme_resources.grd` now emits `#include "chrome/grit/webui_theme_resources.h"`, which the product renaming in
  `tools/grit/grit/grd_reader.py` (`Cromite-Branding.patch`) turned into `cromite/grit/...`: `chrome/grit/` is
  now protected like the other paths.
- With `build_with_model_execution = false` (`Disable-all-predictors-code.patch`), new 159 callers of the model
  execution code no longer link, and are neutralized in the patch's style:
  - the desktop "intelligent scan" Safe Browsing delegate now calls `CreateModelBrokerClient()->RequestAssetsFor()`,
    a null pointer dereference since `CreateModelBrokerClient()` returns `nullptr`: the factory returns `nullptr`
    on desktop too, as the patch already did on Android;
  - Live Caption's small expert model (`chrome/browser/speech/`): `ModelBrokerClient` uses under `#if false`,
    same runtime behavior (the client was always null);
  - Glic contextual cueing preconnected to the model execution service: its URL is now empty, so no preconnect;
  - `OptimizationGuideKeyedService::StartStreamingSession()` (new, used by TTC): returns `nullptr`.
- `chrome://infobar-internals` (new) could trigger the Google API keys infobar that
  `Do-not-build-API-keys-infobar.patch` removes: that trigger is removed too.
- Android settings: the Chrome preference widgets are no longer persistent by default
  (`SettingsUtils.initializePreferenceDefaults()` calls `setPersistent(false)` unless the XML sets
  `android:persistent`). Ten Cromite switches relied on the androidx persistence, either to show their state again
  (close tabs on exit, open external links in incognito, custom tab intents, tab grid icons, pixel perfect mode) or
  to store it at all (enable accessibility and the four selection popup switches): their XML entries now set
  `android:persistent="true"` (`Cromite-Branding--improve-settings-ui.patch`, `Android-Pixel-Perfect-Mode.patch`,
  `Disable-Accessibility-service-by-default.patch`, `Customize-selection-popup.patch`).
- `PrivacySettings` now removes the Universal Opt-Out row with `removePreference(findPreference(...))` when the
  setting is hidden, which crashes with `privacy_preferences_cromite.xml` (it has no such row): a null check is
  added in `Cromite-Branding--improve-settings-ui.patch`.
