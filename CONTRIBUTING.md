# Contributing to kr0m1t3

Thanks for your interest in kr0m1t3. Please read this page before opening an issue or a pull request: contributions
that do not follow it will be closed.

kr0m1t3 accepts two kinds of contributions:

- [bug reports](#reporting-a-bug);
- [patches](#submitting-a-patch) that fix a bug or improve privacy and security.

Everything goes through [GitHub issues](https://github.com/holly-h4rt/kr0m1t3/issues): questions, bug reports, and the
discussion of a patch before you write it.

## kr0m1t3 or Cromite?

kr0m1t3 is based on [Cromite](https://github.com/uazo/cromite): most of its patches come from there, ported to recent
Chromium versions. Before reporting a bug, check whether it also happens in the latest Cromite release.

- **The bug also happens in Cromite:** report it to [Cromite](https://github.com/uazo/cromite/issues), not here.
- **The bug only happens in kr0m1t3:** it comes from the port to a newer Chromium or from a kr0m1t3 patch
  (`build/patches/kr0m1t3-*.patch`). Report it here.
- **The bug also happens in Chromium:** report it to the
  [Chromium issue tracker](https://issues.chromium.org/issues), after reading the
  [bug reporting guidelines](https://www.chromium.org/for-testers/bug-reporting-guidelines).

## Reporting a bug

1. Update to the [latest release](https://github.com/holly-h4rt/kr0m1t3/releases/latest) and check that the bug is still
   there.
2. Search the [existing issues](https://github.com/holly-h4rt/kr0m1t3/issues?q=is%3Aissue), open and closed.
3. Open an issue with the bug report template and fill in every field. Report only what you observed yourself.

Useful information for a crash:

- **Android:** `adb logcat | grep -E '( cr_|kr0m1t3|chromium)'`, or the dump from `chrome://crashes`.

### Security issues

kr0m1t3 has no private channel for security reports: open a public issue. Vulnerabilities in Chromium itself go to the
[Chromium security team](https://www.chromium.org/Home/chromium-security/reporting-security-bugs/).

## Submitting a patch

Open an issue first if the change is not a small fix, so that we agree on the approach before you spend time on it.
Pull requests target the `master` branch.

### What fits kr0m1t3

kr0m1t3 follows the [goals](./README.md#goals) of Cromite. A patch is welcome if it fixes a bug or limits tracking,
fingerprinting or the integration between the browser and its manufacturer. When a patch disables a Chromium feature,
it should add a flag in `chrome://flags` to turn it back on, as the other patches do.

These patches will be refused:

- anything that brings back a Google or Microsoft Bing service, search engine or integration, including Google Play,
  Google Play services, Firebase, GMS, ML Kit and Play Core;
- anything that adds an app store distribution channel, including F-Droid or Google Play;
- telemetry, tracking, or requests to third parties that the user did not ask for;
- anything that weakens a protection enabled by default;
- changes unrelated to privacy or security (cosmetic changes, features found in other browsers).

### Format

kr0m1t3 is a list of patches applied to Chromium, not a fork of the Chromium source:

- `build/RELEASE` gives the Chromium version the patches apply to;
- `build/cromite_patches_list.txt` gives the order in which they are applied with `git am`;
- `build/cromite.gn_args` gives the build arguments;
- `build/patches/` contains the patches.

To change an existing patch, fix it in the patch that introduced the code and export it again; do not add a
second patch that changes the first one.

A new patch:

- is exported with `git format-patch`, one change per patch;
- is named `kr0m1t3-<Subject>.patch`, after its subject (`Subject: Remove ML Kit` →
  `kr0m1t3-Remove-ML-Kit.patch`);
- is added at the end of `build/cromite_patches_list.txt`, unless it has to be applied earlier;
- explains in its description what it changes and why;
- ends its description with the licence line, before the `---`:

  ```
  License: GPL-2.0-or-later - https://spdx.org/licenses/GPL-2.0-or-later.html
  ```

Keep the diff to what the change needs: no unrelated whitespace or formatting changes.

### Proof of work

A pull request that changes a patch must show that it works. In the pull request, include:

1. **The patches apply:** the full list applies with `git am` on the Chromium version of `build/RELEASE`.
2. **kr0m1t3 builds:** the Android arm64 build and the end of the build output.
3. **A test at runtime:** the device or emulator, the steps you followed, and the result before and after the change.
4. **Screenshots or logs** that show the result (screenshot, logcat, console output, a fingerprinting test page…).
5. **An explanation of the code**, in your own words: what each part of the patch does and why.

## AI tools

AI-assisted contributions are accepted. Fully AI-generated ones are not.

If you used an AI tool, for an issue or a pull request:

- say so, with the tool and what you used it for;
- read and understand every line you submit: you must be able to explain and defend it without the tool;
- for a patch, provide the full [proof of work](#proof-of-work).

Contributions that look generated and not reviewed will be closed without discussion.

## Code of conduct

See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). It applies to issues, pull requests, commits and Discussions.

## Licence

By contributing, you agree that your patches are published under the
[GNU GPL-2.0-or-later](https://spdx.org/licenses/GPL-2.0-or-later.html) licence, and the rest of your contribution
under the [GNU GPL v3](./LICENSE), like the rest of kr0m1t3.
