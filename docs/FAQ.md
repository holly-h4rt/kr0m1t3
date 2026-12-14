# Frequently Asked Questions

## What is the difference between Kromite and Cromite?
Kromite is a fork of [Cromite](https://github.com/uazo/cromite). It keeps Cromite's patches on a more recent Chromium
and adds its own: stricter defaults, Brave's adblock-rust filtering engine, ClearURLs, LocalCDN, a secure DNS fallback
and more. The [README](../README.md#kromite-and-cromite) lists the differences.

Kromite is a separate application: you can install it next to Cromite. The two never share a profile.

## Does Google Sync/Translate/Data saver/IP protection work?
No. Only Google's own builds are allowed to use these Google APIs, so no Chromium-based project can offer them, and they
would not be privacy-friendly anyway.

## Does Kromite require root?
No.

## Is Kromite de-googled?
Yes. If you find a connection to a cloud service, please report it in an issue.

Kromite uses Cromite's [Internal firewall patch](../build/patches/Internal-firewall.patch) to block unwanted
connections, and [ungoogled-chromium: no special hosts/domains](../build/patches/ungoogled-chromium-no-special-hosts-domains.patch)
to remove the code that points to Google servers (despite its name, this patch has nothing to do with the
ungoogled-chromium project). On Android, Kromite also removes the Google integrations added in Chromium 159: Firebase
Cloud Messaging, Play In-App Updates, Google Play services in WebAuthn and ML Kit.

## Does Kromite support DRM media?
No. It is unclear whether a DRM licence retrieved from outside is bound to the device, and how to delete it properly.

## Is Kromite on the Play Store or F-Droid?
Neither, for now. Download it from the [releases](https://github.com/askanen/kromite/releases). On Android, the
built-in updater can notify you of new versions (you can turn it on at first start, or later in About Kromite).

## Does Kromite support extensions on Android?
Yes, experimentally: extensions are on by default and can be turned off in Settings > Developer options. They can't be
installed from the Chrome Web Store, only by hand.

## Why do push notifications not work on this website?
Chromium delivers [Push API](https://w3c.github.io/push-api/) messages through Google's cloud messaging service.
Kromite disables it, so push notifications from websites can't work.

## Can TWA/PWAs be installed?
No. TWAs are generated server-side on googleapis.com, which Kromite blocks.

Home screen shortcuts that open a site without the browser interface are supported.

## Does Kromite support the Android autofill framework?
Yes, but it is off by default, because it sends the address of the page to the autofill app you chose. You can turn it
on in the settings.

## Does Kromite support casting media content?
No, it would require Play Store binary blobs.

## Why is Google not in the search engines?
Kromite uses DuckDuckGo by default and doesn't offer Google or Microsoft Bing. You can still add any search engine:

- desktop: Settings > Search engine > Manage search engines and site search > Add, with
  `https://www.google.com/search?q=%s`, then "Make default";
- Android: run one search on the site, then pick it under "Recently visited" in Settings > Search engine.

## Why can't I open http:// sites?
Kromite blocks unencrypted HTTP by default, after HTTPS upgrades had their chance. To allow it, turn the setting off in
`chrome://settings/security` (Settings > Privacy and security on Android) and relaunch. Local devices such as routers
and printers, and the login pages of some public Wi-Fi networks, need this.

## Why does WebGL not work?
WebGL is blocked by default, as in Cromite, because it exposes a lot to fingerprinting. Allow it for one site or for
all sites in Settings > Privacy and security > Site settings > WebGL (`chrome://settings/content/webgl`).

## Some websites show ads, how can I fix this?
Kromite blocks ads with the public filter lists listed in the ad blocker settings. If an ad gets through, check first
whether the list is the cause and, if so, report it to the list's maintainers.

## Which ad blocker does Kromite use?
Brave's [adblock-rust](https://github.com/brave/adblock-rust) engine decides which requests are blocked. It runs in its
own sandboxed process and follows the lists the way uBlock Origin does (`$important`, `$badfilter`…). Cromite's eyeo
engine takes over if adblock-rust stops answering, and you can choose the engine in the ad blocker settings.
"Acceptable ads" are removed.

## This website is not performing well with Kromite, how can I fix this?
Kromite comes with [JavaScript JIT](https://hacks.mozilla.org/2017/02/a-crash-course-in-just-in-time-jit-compilers/)
disabled by default (see below). You can turn it back on for a site you trust.

The random time zone of Discretion mode also gives each page its own processes, which uses more memory. You can turn it
off in `chrome://settings/privacy-control` (Settings > Privacy on Android).

## Why is JIT disabled by default? How to enable JIT selectively per site?
JIT (Just-In-Time compilation) is a feature of V8, the Chromium module that runs JavaScript: it compiles JavaScript to
make it faster.

JIT has been the source of many exploits that escape the Chromium sandbox. Its memory is readable, writable and
executable, so a bug such as a use-after-free in a JavaScript callback can be used to insert code. JIT also allows
shared memory between frames, a useful but risky feature.

For this reason, Bromite, Cromite and Kromite disable JIT by default: pages run slower, but the attack surface is
smaller.

If you trust a site, need more performance or need WebAssembly, you can turn JIT on for that site only:
<details>
<summary>Show me how</summary>

<img src="https://github.com/user-attachments/assets/e350754d-6dbf-4d86-a532-27dd390ca0ff">
<br>
<img src="https://github.com/user-attachments/assets/ef112ee5-f4ac-48bb-be46-9e21cbf9a165">
<br>
<img src="https://github.com/user-attachments/assets/f90811cd-46aa-4327-b36d-1c87150a2bb2">
<br>
</details>

## YouTube links don't open the YouTube app (Open links in external apps)
Kromite blocks opening apps from the web by default. Along with the app, information can be passed that can't be
filtered: a YouTube link certainly sends the address of the video, but maybe other data too, which could link your web
browsing with your activity in the app.

You can turn this off and allow apps to be opened:

<details>
<summary>Show me how</summary>

<img src="https://github.com/user-attachments/assets/b852f2da-8560-4431-aa8f-157ceb05c058">
<br>
<img src="https://github.com/user-attachments/assets/3926128a-21ab-4df1-a773-a0a9545155ad">
<br>
</details>

## Do you accept donations?
No. If you want to support the work Kromite is built on, consider [donating to Cromite](https://www.paypal.com/pools/c/9hEHZ6tElk).
