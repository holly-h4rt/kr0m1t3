# Kromite privacy policy

Kromite collects no data. It has no account, no analytics, no crash reporting and no installation counter: the
maintainers never receive anything about you or how you use the browser.

This page lists what Kromite itself connects to, what those services can see, and what stays on your device. Websites
you visit and services you choose (search engine, extensions, filter lists you add) apply their own privacy policies.

## Connections made by default

| What | Where | When | What the server sees |
|---|---|---|---|
| Ad blocker filter lists | `askanen.github.io/kromite/filters/` and, for the Kromite experimental list, `raw.githubusercontent.com` | at most once a day | your IP address and which lists you use |
| Secure DNS | Quad9, then Digitale Gesellschaft, Control D and AdGuard if the previous one refuses or fails | each time a site name is resolved | your IP address and the site names you resolve |
| Fonts for the fingerprinting protection (Android) | `askanen.github.io/kromite/components/` | once, about 60 MB | your IP address |

**Filter lists** are copies of the public lists (EasyList, EasyPrivacy, Fanboy's lists…) that a daily job publishes
on Kromite's GitHub Pages site, so the list authors' servers don't see you. Downloads carry no cookies and can't be
redirected to another server. Lists you add yourself are downloaded from their own address.

**Secure DNS** uses DNS-over-HTTPS in secure mode: your DNS queries are encrypted and never go to the system or
plaintext DNS. All four providers are unfiltered. A query goes to the next provider only when the previous one refuses
or fails, so usually only Quad9 sees it. Kromite sends no background test queries to the providers in secure mode.
You can pick another provider or turn secure DNS off in the settings.

**Fonts**: the font set is the one Cromite publishes, signed by uazo. Once installed, it is not checked again.

GitHub (Microsoft) hosts all of Kromite's downloads and keeps its own logs under the
[GitHub privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).
The Kromite maintainers have no access to these logs and run no analytics.

Chromium checks whether IPv6 works by opening a UDP socket to RIPE NCC's `k.root-servers.net` (`2001:7fd::1`) instead
of a Google address; no data is sent. When a page fails with a DNS error, the error page may resolve `www.ripe.net`
to tell whether you are offline.

## Connections you can turn on

- **Update check (Android):** off unless you tick it at first start or in About Kromite. Kromite then asks
  `github.com/askanen/kromite/releases` for the latest version at most every 3 days (an hour later after a failure).
  On Windows and Linux there is no built-in update check.
- **Search suggestions:** off by default. When on, what you type in the address bar is sent to your search engine
  (DuckDuckGo by default), with your IP address and its cookies. Text that looks like a password, a local file name or
  a URL that is normally encrypted is never sent. A single word is always searched, never looked up as a host name.
- **Extension updates (desktop):** off by default. When on, the list of your extensions is sent to Google's servers.
- **Native Android autofill:** off by default. When on, the address of the page is sent to the autofill app you chose.
- **Extensions:** an extension you install can read and change what you browse, depending on its permissions. Its own
  privacy policy applies.

Kromite offers neither Google nor Microsoft Bing as a search engine. If you add one yourself, its privacy policy
applies to your searches.

## What websites see

Kromite keeps Cromite's protections against fingerprinting and adds its own:

- **Discretion mode** (on by default): websites get English and a random time zone, drawn again at each page load.
- **Reduced language list:** only the base language you prefer, without region, if Discretion mode is off.
- **ClearURLs:** tracking parameters are removed from links before they are opened. The rules are built into Kromite,
  nothing is downloaded.
- **LocalCDN:** 96 common web libraries are served from copies built into Kromite, so public CDNs don't see the
  pages you visit.
- **Permissions** (location, camera, microphone, clipboard, Bluetooth, USB, local network…) are blocked by default.
  You can allow them per site.
- **Unencrypted HTTP** is blocked by default.
- WebGL and JavaScript JIT are off by default; no X-Geo header is ever sent.

These protections are not complete. If you need strong anonymity, use [Tor Browser](https://www.torproject.org/download/).

## Disabled features

These Chromium features are disabled and can't be turned back on: Safe Browsing, unwanted software protection
(Windows), crash and log upload, usage statistics, RLZ, Chrome Variations, sign-in and sync, Privacy Sandbox, Translate,
spelling suggestions, Touch to Search, image descriptions, speech to text, SSL certificate reporting, push messaging,
network time, surveys, media licence and DRM provisioning, Data Saver (only the `Save-Data` header can be sent), and
network predictions (DNS prefetch, preconnect, page prefetch).

Google components are never downloaded or updated. Crashes are recorded only on the device (`chrome://crashes`).

## Data on your device

By default, Kromite keeps no history, deletes the cache, passwords and form data at startup, and on Android closes
tabs on exit. You can change these settings.

Browsing data is stored on disk without encryption, as in Chromium; protecting it is left to the operating system. On
Windows, only cookies are encrypted. Incognito mode keeps its data in memory and deletes it when the last incognito
window closes; it doesn't hide your browsing from websites, your network or your internet provider.

The new tab page shows sites built from your own browsing, stored locally and never sent.

## Android and Google

Kromite removes the references to Google Play services, Firebase Cloud Messaging, Play In-App Updates and ML Kit, so
it sends no browsing data to Google directly. Android itself may still collect information through its own APIs; an
alternative Android system reduces that risk.

## Contact and changes

Questions about this policy go in the [issues](https://github.com/askanen/kromite/issues). Changes are recorded in the
[history of this file](https://github.com/askanen/kromite/commits/master/docs/PRIVACY_POLICY.md).
