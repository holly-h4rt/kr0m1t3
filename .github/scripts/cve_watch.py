#!/usr/bin/env python3
"""Daily CVE watch for Kromite.

Compares the Chromium version Kromite is built on (build/RELEASE) with the
security fixes Google has published since, and opens or updates GitHub issues:

- one tracking issue per Kromite version, listing the Chromium security fixes
  Kromite does not have yet (new fixes are announced in a comment);
- one issue per Chromium CVE that CISA lists as exploited in the wild and that
  Kromite does not have yet.

Sources (public, no account needed):
- Chrome Releases blog feed (CVE lists of stable updates);
- Chrome version history API (latest stable per platform);
- CISA Known Exploited Vulnerabilities catalog.

Standard library only. Needs `gh` and GH_TOKEN with issues: write.
Usage: cve_watch.py [--dry-run]
"""

import json
import os
import re
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = os.environ.get("GITHUB_REPOSITORY", "askanen/kromite")
LABELS = ["Critical", "security", "chromium"]
ASSIGNEE = "askanen"
UA = {"User-Agent": "kromite-cve-watch"}
FEED = "https://chromereleases.googleblog.com/feeds/posts/default?max-results=100"
HISTORY = ("https://versionhistory.googleapis.com/v1/chrome/platforms/{}/channels/stable/"
           "versions?order_by=version%20desc&pageSize=1")
KEV = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
SEVERITIES = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
CVE_LINE = re.compile(r"\b(Critical|High|Medium|Low)\s+(CVE-\d{4}-\d{4,7})\s*:\s*([^<\n]+)")
VERSION = re.compile(r"\b(\d{2,3})\.0\.(\d{4})\.(\d{1,3})\b")
ATOM = "{http://www.w3.org/2005/Atom}"


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def vtuple(v):
    return tuple(int(x) for x in v.split("."))


def stable_versions():
    out = {}
    for platform in ("android", "linux", "win"):
        try:
            data = json.loads(fetch(HISTORY.format(platform)))
            out[platform] = data["versions"][0]["version"]
        except Exception as e:  # informative only
            out[platform] = f"unknown ({e.__class__.__name__})"
    return out


def feed_fixes():
    """CVE -> (severity, description, first Chromium version that fixes it, post URL)."""
    root = ET.fromstring(fetch(FEED))
    fixes = {}
    for entry in root.iter(ATOM + "entry"):
        content = entry.findtext(ATOM + "content") or ""
        text = re.sub(r"<[^>]+>", "\n", content).replace("&nbsp;", " ")
        cves = CVE_LINE.findall(text)
        versions = [".".join((a, "0", b, c)) for a, b, c in VERSION.findall(text)]
        if not cves or not versions:
            continue
        fixed_in = max(versions, key=vtuple)
        link = next((l.get("href") for l in entry.iter(ATOM + "link") if l.get("rel") == "alternate"), "")
        for sev, cve, desc in cves:
            desc = " ".join(desc.split())[:140]
            known = fixes.get(cve)
            # keep the earliest version that fixes it
            if known is None or vtuple(fixed_in) < vtuple(known[2]):
                fixes[cve] = (sev, desc, fixed_in, link)
    return fixes


def kev_chromium():
    data = json.loads(fetch(KEV))
    return {v["cveID"]: v for v in data["vulnerabilities"]
            if "chrom" in (v.get("product", "") + v.get("vulnerabilityName", "")).lower()}


def gh(*args, input_text=None):
    r = subprocess.run(["gh", *args], input=input_text, text=True, capture_output=True)
    if r.returncode:
        raise RuntimeError(f"gh {' '.join(args[:2])}: {r.stderr.strip()}")
    return r.stdout


def find_issue(marker):
    out = gh("issue", "list", "-R", REPO, "--state", "all", "--label", "Critical", "--limit", "200",
             "--json", "number,state,body")
    for issue in json.loads(out):
        if marker in (issue.get("body") or ""):
            return issue
    return None


def create_issue(title, body, dry):
    if dry:
        print(f"\n--- would create: {title}\n{body}")
        return
    args = ["issue", "create", "-R", REPO, "--title", title, "--body-file", "-", "--assignee", ASSIGNEE]
    for label in LABELS:
        args += ["--label", label]
    print(gh(*args, input_text=body).strip())


def table(rows, kev):
    """Critical, High and exploited CVEs in a table; Medium and Low as counts (issue bodies are capped at 65 536 characters)."""
    shown = [r for r in rows if r[1][0] in ("Critical", "High") or r[0] in kev]
    rest = [r for r in rows if r not in shown]
    lines = ["| Severity | CVE | Fixed in | Description |", "|---|---|---|---|"]
    for cve, (sev, desc, fixed_in, link) in shown:
        flag = " **exploited in the wild (CISA KEV)**" if cve in kev else ""
        lines.append(f"| {sev} | [{cve}](https://www.cve.org/CVERecord?id={cve}){flag} | "
                     f"[{fixed_in}]({link}) | {desc.replace('|', '/')} |")
    if rest:
        counts = {}
        for _, (sev, _, _, _) in rest:
            counts[sev] = counts.get(sev, 0) + 1
        posts = sorted({f"[{f[2]}]({f[3]})" for _, f in rest})
        lines.append("\nAlso " + ", ".join(f"{n} {sev}" for sev, n in counts.items())
                     + " (not listed, see " + ", ".join(posts) + ").")
    text = "\n".join(lines)
    return text if len(text) < 55000 else text[:55000].rsplit("\n", 1)[0] + "\n\n(truncated)"


def main():
    dry = "--dry-run" in sys.argv
    current = Path("build/RELEASE").read_text().strip()
    fixes = feed_fixes()
    kev = kev_chromium()
    stable = stable_versions()
    missing = sorted(((c, f) for c, f in fixes.items() if vtuple(f[2]) > vtuple(current)),
                     key=lambda x: (SEVERITIES.get(x[1][0], 9), x[0]))
    print(f"Kromite {current}; stable {stable}; {len(fixes)} CVEs in feed; {len(missing)} missing; "
          f"{len(kev)} Chromium entries in KEV")

    # 1. tracking issue for this Kromite version
    if missing:
        marker = f"<!-- cve-watch:missing:{current} -->"
        stable_line = ", ".join(f"{p}: `{v}`" for p, v in stable.items())
        body = (f"{marker}\nKromite is built on Chromium `{current}`. Google has published "
                f"{len(missing)} security fixes since then (latest stable: {stable_line}).\n\n"
                f"{table(missing, kev)}\n\nThis issue is updated by the daily CVE watch "
                f"(`.github/workflows/cve-watch.yml`). Close it when a Kromite release ships a "
                f"Chromium version that includes these fixes.\n<!-- cves:{','.join(c for c, _ in missing)} -->")
        issue = find_issue(marker)
        if issue is None:
            create_issue(f"Kromite {current} is missing {len(missing)} Chromium security fixes", body, dry)
        elif issue["state"] == "OPEN":
            old = set(re.search(r"<!-- cves:([^>]*) -->", issue["body"]).group(1).split(",")) \
                if "<!-- cves:" in issue["body"] else set()
            new = [(c, f) for c, f in missing if c not in old]
            if new and not dry:
                gh("issue", "edit", str(issue["number"]), "-R", REPO, "--title",
                   f"Kromite {current} is missing {len(missing)} Chromium security fixes",
                   "--body-file", "-", input_text=body)
                gh("issue", "comment", str(issue["number"]), "-R", REPO, "--body-file", "-",
                   input_text=f"@{ASSIGNEE} {len(new)} new security fixes:\n\n{table(new, kev)}")
            print(f"issue #{issue['number']}: {len(new)} new")

    # 2. one issue per exploited-in-the-wild CVE that Kromite lacks
    for cve, (sev, desc, fixed_in, link) in missing:
        if cve not in kev:
            continue
        marker = f"<!-- cve-watch:kev:{cve} -->"
        if find_issue(marker) is not None:
            continue
        v = kev[cve]
        body = (f"{marker}\n**{cve}** is exploited in the wild (CISA KEV, added {v.get('dateAdded')}) "
                f"and Kromite `{current}` does not have the fix.\n\n"
                f"- Severity: {sev}\n- {desc}\n- Fixed in Chromium [{fixed_in}]({link})\n"
                f"- CISA: {v.get('vulnerabilityName', '')}\n\nShip a Kromite release on Chromium "
                f"`{fixed_in}` or later as soon as possible, or backport the fix.")
        create_issue(f"{cve} exploited in the wild: fixed in Chromium {fixed_in}, not in Kromite", body, dry)


if __name__ == "__main__":
    main()
