<div align="center">

<img src="docs/images/kr0m1t3_icon.png" width="128" alt="kr0m1t3 logo" title="kr0m1t3 - take back your browser!" />

# kr0m1t3 (a Cromite fork, itself a Bromite fork) - Take back your browser

A privacy-focused [Chromium](https://www.chromium.org/Home) browser with built-in ad blocking,<br>
based on [Cromite](https://github.com/uazo/cromite) by uazo, the successor of [Bromite](https://github.com/bromite/bromite) by csagan5.

kr0m1t3 is built and supported on **Android arm64** only. There are no Linux, Windows, Android arm32 or Android x64 builds.

<a href="https://github.com/holly-h4rt/kr0m1t3/releases/latest"><img src="https://img.shields.io/github/v/release/holly-h4rt/kr0m1t3?label=release&color=e6b012" alt="current kr0m1t3 release" /></a>
<img src="https://img.shields.io/badge/Chromium-159.0.8154.107-4285f4" alt="Chromium version" />
<a href="https://github.com/uazo/cromite"><img src="https://img.shields.io/badge/based%20on-Cromite-5e9a42" alt="based on Cromite" /></a>
<a href="./LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-blue" alt="license" /></a>

## Privacy limitations

> [!WARNING]
> kr0m1t3's privacy features, including anti-fingerprinting mitigations (which are not comprehensive), **are not to be
> considered useful for journalists and people living in countries with freedom limitations**. Please look at
> [Tor Browser](https://www.torproject.org/download/) in such cases (better to use the desktop version).

Please note that this project is not free of bugs and that changing the behaviour of a browser can be risky and not
without problems.

## kr0m1t3 and Cromite (who edited it? it was ed. ed edited it)

kr0m1t3 is a **separate application**, not an update of Cromite: you can keep Cromite and install kr0m1t3 next to it.
The two browsers never share a profile, and kr0m1t3 does not import anything from Cromite or Chromium.

| | Cromite | kr0m1t3 |
|---|---|---|
| Chromium base | 153 | 159.0.8154.107 |
| Android package | `org.cromite.cromite` | `org.hollyh4rt.kr0m1t3` |
| Updates, filters and help | `uazo/cromite` | `holly-h4rt/kr0m1t3` |
| Default search engine | Google | DuckDuckGo |
| Google and Bing in the search engines | Yes, plus Google in English and the @gemini and @aimode shortcuts | No |

kr0m1t3 keeps all of Cromite's patches, except the tab switcher list mode, whose code was removed from Chromium. On top
of them, kr0m1t3 adds a few patches of its own, each one in a separate file (`build/patches/kr0m1t3-*.patch`):

- **New web features of Chromium 154 to 159 disabled by default**, each with a flag to turn it back on: HTML in canvas,
  the web install API, WebRTC diagnostic logging and digital credentials creation.
- **More fingerprinting protection:** offscreen canvas throttled to 60 Hz, the `measureText()` noise also applied to
  `shapeText()`, and a reduced language list, an idea from Vanadium: websites only get the base language of the first
  preferred language, without region (`fr` for `fr-CA`), in the `Accept-Language` header, `navigator.languages` and
  `Intl`. It is on by default and can be turned off in `chrome://settings/languages`.
- **Discretion mode**, in a new page `chrome://settings/privacy-control` (Settings > Privacy on Android). It makes
  you look like many other users. Language and time zone are set apart:
  - language (on by default, `en-US`): websites get either English (`en-US`) everywhere, or a common English region
    (`en-GB`, `en-CA`, `en-AU`…) with random `q=` weights in the `Accept-Language` header, drawn again at each page
    load;
  - time zone (on by default): a random time zone drawn again at each page load, or the system one.

  Random draws give each page its own renderer processes, which uses more memory. Each setting also has a flag in
  `chrome://flags` (`reduce-accept-language-list`, `discretion-english-us`, `discretion-random-english-region`,
  `discretion-random-timezone`): on *Default*, the setting decides.
- **Unencrypted HTTP blocked by default:** `http://` and `ws://` requests fail, after HSTS and HTTPS upgrades have
  had their chance. A setting in `chrome://settings/security` (Settings > Privacy and security on Android) allows them
  again, after a confirmation that explains the risk, and applies after a relaunch. Local devices (router, printer,
  `localhost`) and captive portal pages served over HTTP need this setting.
- **Stricter defaults, from [celenity's Better Cromite guide](https://github.com/celenityy/better-cromite):** every
  permission a website can request (location, camera, microphone, clipboard, USB, Bluetooth, local network…) is blocked
  by default, while images, sound and automatic downloads are allowed; secure DNS with a list of providers (see below); no history kept, and
  history, cache, passwords and form data deleted on startup; tabs closed on exit on Android; EasyPrivacy and Fanboy's
  notifications and social lists subscribed, anti-circumvention filters and snippets on, 1Hosts (no longer maintained)
  dropped. Everything can be changed back in the settings.
- **AI Mode turned off:** the AI Mode eligibility requests to Google, the AI Mode popup and buttons of the address bar
  and the new tab page, Lens hand-over to AI Mode, the contextual tasks side panel and WebMCP are disabled by default,
  following Vanadium. Each one can be switched back in `chrome://flags`.
- **No Google Play support and no Google Play libraries** on Android: the Google Play services, Firebase Cloud
  Messaging, Play In-App Updates (Play Core), Google Play services in WebAuthn and ML Kit integrations added in
  Chromium 159 are removed from the build and from the APK, not only disabled. kr0m1t3 is not distributed through
  Google Play.
- **No Google or Bing search:** DuckDuckGo is the default search engine, and neither Google nor Microsoft Bing is
  offered as a search engine any more, nor are the @gemini and @aimode shortcuts.
- **Universal Opt-Out disabled:** Cromite's own Global Privacy Control setting stays in charge.
- **Hardened defaults, as in Vanadium** (the GrapheneOS browser): origin-keyed processes, no default browser promos
  and no AI mode button for third-party search engines. Each one can be switched back in `chrome://flags`.
- **Fixes** for bugs inherited from Cromite: certificate exceptions not cleared with history, a crash with the
  `chromium:` scheme, ad element hiding on prerendered pages, no sound in MP4 videos on Android (AAC), and
  `chrome://adblock-internals` sometimes blank. The new Skills data of Chromium 159 is also cleared on exit.
- **Safer ad blocker:** trackers hidden behind a DNS alias (CNAME) are blocked again (the check was broken in Cromite),
  filter list downloads carry no cookies, a list that is not a filter list (an error page, for example) can no longer
  replace the installed one, and lists can no longer redirect to another server. Filter lists are checked once a day instead of at nearly every
  startup.
- **adblock-rust, Brave's filtering engine, decides which requests are blocked.** It runs in its own sandboxed process,
  with the eyeo engine as the fallback if it stops answering. `$important` and `$badfilter` rules apply as the lists
  intend, and the sites you allow stay allowed. The engine can be changed in the ad blocker settings.
- **ClearURLs:** tracking parameters are removed from links before they are opened, with the ClearURLs rules built
  in. On by default, in `chrome://settings/privacy-control`.
- **LocalCDN:** common web libraries (96 of them: jQuery, Bootstrap, Font Awesome, Google Fonts…) are served from
  copies built into kr0m1t3, so public CDNs do not see the pages you visit; a request still goes to the CDN when the
  copy does not match the integrity a page asks for. On by default, in `chrome://settings/privacy`.
- **Secure DNS fallback:** the default secure DNS is a list, Quad9 (unfiltered), Digitale Gesellschaft, Control D
  (unfiltered) and AdGuard (unfiltered). When a provider refuses a request, as Quad9 does from France, kr0m1t3 asks the
  next one and tries the refused provider again later. No startup probes are sent to every provider.
- **Branding:** name, yellow logo and application identifiers.

## Docs

- [Privacy Policy](./docs/PRIVACY_POLICY.md)
- [Features](./docs/FEATURES.md)
- [FAQ](./docs/FAQ.md)
- [How to build](./docs/HOW_TO_BUILD.md): Android arm64 only
- [Patch list](./docs/PATCHES.md)
- [Notes for Cromite](./docs/UPSTREAM_NOTES.md): bugs found in Cromite and porting notes for Chromium 159

## Releases

All built versions are published as [releases](https://github.com/holly-h4rt/kr0m1t3/releases).
kr0m1t3 is not distributed on Google Play, F-Droid or any other app store.

Only Android arm64 is built and published:

- [arm64_ChromePublic.apk](https://github.com/holly-h4rt/kr0m1t3/releases/latest/download/arm64_ChromePublic.apk): the browser APK;
- `arm64_ChromePublic.apk.mapping`: the proguard file for Java stack trace deobfuscation.

The fonts component used by the font fingerprinting protection on Android (`fonts_component.zip`, the same file as
Cromite's, signed by uazo) and the ad block filter lists are served from
[holly-h4rt.github.io/kr0m1t3](https://holly-h4rt.github.io/kr0m1t3/components/query4_0.json), not attached to releases.

### Auto-update on Android

You will not automatically receive notifications about new updates (and wont be able to install them) through the auto updater.
You will not be asked whether you want to turn it on during the first start-upor at all.


## Credits

kr0m1t3 would not exist without:

- **[uazo](https://github.com/uazo)** and **[Cromite](https://github.com/uazo/cromite)**, on which kr0m1t3 is entirely
  based: most of kr0m1t3's patches come from Cromite;
- **[csagan5](https://github.com/csagan5)** and **[Bromite](https://github.com/bromite/bromite)**, the original project
  and its research work, and the projects Bromite took patches from:
  - [Iridium project](https://github.com/iridium-browser)
  - [ungoogled-chromium](https://github.com/Eloston/ungoogled-chromium)
  - [ungoogled-chromium-android](https://github.com/ungoogled-software/ungoogled-chromium-android)
  - [GrapheneOS](https://github.com/GrapheneOS), for some security patches
  - [Inox patchset](https://github.com/gcarq/inox-patchset) (via ungoogled-chromium)
  - [Brave Browser](https://github.com/brave/brave-core)
- [celenity](https://github.com/celenityy), whose [Better Cromite](https://github.com/celenityy/better-cromite) guide
  gives kr0m1t3 its stricter defaults;
- [Vanadium](https://github.com/GrapheneOS/Vanadium), the GrapheneOS browser, for its hardened defaults and the
  reduced language list;
- the [Chromium project](https://www.chromium.org/Home) and its developers;
- [austinhuang0131](https://github.com/austinhuang0131) for the original SVG icon, recolored for kr0m1t3.


## License

kr0m1t3 is published under the [GNU GPL v3](./LICENSE).
The patches published as part of the Bromite project are released under the GNU GPL v3 only.
Cromite and kr0m1t3 specific patches are under the GNU GPL-2.0-or-later licence.
Each individual patch contains specific information on the licence used.
