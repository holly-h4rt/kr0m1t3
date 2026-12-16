#!/usr/bin/env python3
"""Remove the signature from an Android APK.

Chromium always signs the APKs it builds, using the debug key unless
USE_KEYSTORE is set. This script rewrites each APK without the v1 (JAR)
signature files and without the v2/v3 APK Signing Block, then aligns it with
zipalign when that tool is available. The result can be signed with another
key, for example the kr0m1t3 release key.

Usage:
    strip_apk_signature.py [--zipalign PATH] [--no-align] APK [APK ...]
"""

import argparse
import mmap
import os
import shutil
import struct
import subprocess
import sys
import zipfile
from typing import List, Optional

SIGNATURE_SUFFIXES = (".SF", ".RSA", ".DSA", ".EC")
SIGNATURE_MAGIC = b"APK Sig Block 42"


def is_signature_entry(name: str) -> bool:
    upper = name.upper()
    if not upper.startswith("META-INF/"):
        return False
    rest = upper[len("META-INF/") :]
    if "/" in rest:
        return False
    return rest == "MANIFEST.MF" or rest.endswith(SIGNATURE_SUFFIXES)


def strip(apk: str) -> None:
    temporary = apk + ".unsigned"
    try:
        with zipfile.ZipFile(apk) as source, zipfile.ZipFile(temporary, "w") as target:
            for info in source.infolist():
                if is_signature_entry(info.filename):
                    continue
                with source.open(info) as reader, target.open(info, "w") as writer:
                    shutil.copyfileobj(reader, writer, 1024 * 1024)
        os.replace(temporary, apk)
    finally:
        if os.path.exists(temporary):
            os.remove(temporary)

    idsig = apk + ".idsig"
    if os.path.exists(idsig):
        os.remove(idsig)


def _version_key(path: str) -> tuple:
    parts = os.path.basename(os.path.dirname(path)).replace("-", ".").split(".")
    return tuple(int(part) if part.isdigit() else 0 for part in parts)


def find_zipalign() -> Optional[str]:
    found = shutil.which("zipalign")
    if found:
        return found

    roots = [
        os.environ.get("ANDROID_HOME"),
        os.environ.get("ANDROID_SDK_ROOT"),
        os.path.expanduser("~/Android/Sdk"),
        os.path.expanduser("~/android-sdk"),
        "/opt/android-sdk",
        "/usr/lib/android-sdk",
    ]
    candidates: List[str] = []
    for root in roots:
        if not root:
            continue
        build_tools = os.path.join(root, "build-tools")
        if not os.path.isdir(build_tools):
            continue
        for version in os.listdir(build_tools):
            candidate = os.path.join(build_tools, version, "zipalign")
            if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
                candidates.append(candidate)
    if not candidates:
        return None
    return max(candidates, key=_version_key)


def align(apk: str, zipalign: str) -> None:
    aligned = apk + ".aligned"
    try:
        commands = [
            [zipalign, "-f", "-P", "16", "4", apk, aligned],
            [zipalign, "-f", "-p", "4", apk, aligned],
        ]
        result = None
        for command in commands:
            if os.path.exists(aligned):
                os.remove(aligned)
            result = subprocess.run(
                command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
            )
            if result.returncode == 0:
                os.replace(aligned, apk)
                return
        stderr = result.stderr.strip() if result else "unknown error"
        raise SystemExit(f"{apk}: zipalign failed: {stderr}")
    finally:
        if os.path.exists(aligned):
            os.remove(aligned)


def verify(apk: str) -> None:
    with zipfile.ZipFile(apk) as archive:
        remaining = [name for name in archive.namelist() if is_signature_entry(name)]
    if remaining:
        raise SystemExit(f"{apk}: signature files remain: {', '.join(remaining)}")

    with open(apk, "rb") as handle:
        with mmap.mmap(handle.fileno(), 0, access=mmap.ACCESS_READ) as mapping:
            eocd = mapping.rfind(b"PK\x05\x06", max(0, len(mapping) - 65557))
            if eocd == -1:
                raise SystemExit(f"{apk}: ZIP end-of-central-directory not found")
            central_directory = struct.unpack_from("<I", mapping, eocd + 16)[0]
            if central_directory < 32:
                raise SystemExit(f"{apk}: invalid central directory offset")
            if mapping[central_directory - 16 : central_directory] != SIGNATURE_MAGIC:
                return
            block_size = struct.unpack_from("<Q", mapping, central_directory - 24)[0]
            block_start = central_directory - 8 - block_size
            if block_size < 24 or block_start < 0:
                return
            if struct.unpack_from("<Q", mapping, block_start)[0] == block_size:
                raise SystemExit(f"{apk}: APK Signing Block remains")


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--no-align", action="store_true", help="do not run zipalign")
    parser.add_argument("--zipalign", help="path to zipalign")
    parser.add_argument("apks", nargs="+", help="APK files to strip")
    args = parser.parse_args(argv)

    zipalign = None
    if not args.no_align:
        zipalign = args.zipalign or find_zipalign()
        if not zipalign:
            print(
                "warning: zipalign not found; the APK is unsigned but not aligned",
                file=sys.stderr,
            )

    for apk in args.apks:
        if not os.path.isfile(apk):
            raise SystemExit(f"{apk}: not a file")
        strip(apk)
        if zipalign:
            align(apk, zipalign)
        verify(apk)
        print(f"unsigned: {apk}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
