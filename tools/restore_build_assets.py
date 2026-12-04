"""Restore pinned public upstream build inputs without publishing binary keystores.

These are OpenZeekr's public Android Auto resources, fonts and Gradle wrapper,
not Z-MORE release signing keys. Every downloaded byte is checked before use.
"""
from pathlib import Path
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "5dad8e2d35b64ceb8f6f76b4a58b2443e2b42260"
REQUIRED = {
    "aa/src/main/res/raw/aaorg.pkcs12",
    "aa/src/main/res/raw/gg.pfx",
    "aa/src/main/res/raw/google.pkcs12",
    "aa/src/main/res/raw/keystore.pkcs12",
    "app/src/main/res/font/inter_variable.ttf",
    "app/src/main/res/font/space_grotesk_variable.ttf",
    "gradle/wrapper/gradle-wrapper.jar",
    "wear/src/main/res/font/space_grotesk_variable.ttf",
}


def verify(data, entry):
    blob = b"blob " + str(len(data)).encode("ascii") + b"\0" + data
    return len(data) == entry["size"] and hashlib.sha1(blob).hexdigest() == entry["sha"]


def main():
    manifest = json.loads((ROOT / "tools/source-binaries.json").read_text(encoding="utf-8"))
    entries = {entry["path"]: entry for entry in manifest if entry["path"] in REQUIRED}
    if entries.keys() != REQUIRED:
        raise SystemExit("Incomplete public build-input manifest")
    for name, entry in entries.items():
        target = ROOT / name
        if target.exists():
            if not verify(target.read_bytes(), entry):
                raise SystemExit(f"Existing build input differs from upstream: {name}")
            continue
        url = f"https://raw.githubusercontent.com/borconi/openzeekr/{COMMIT}/{name}"
        with urllib.request.urlopen(url, timeout=60) as response:
            data = response.read(entry["size"] + 1)
        if not verify(data, entry):
            raise SystemExit(f"Upstream build input checksum mismatch: {name}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    print(f"Verified {len(entries)} pinned public upstream build inputs.")


if __name__ == "__main__":
    main()
