"""Check the actual APK manifests after an application-ID change."""
import argparse
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

ANDROID = "{http://schemas.android.com/apk/res/android}"
APP_ID = "com.mackkydev.zeekrapp"


def verify(apkanalyzer, apk, watch):
    xml = subprocess.check_output(
        [apkanalyzer, "manifest", "print", str(apk)], text=True, encoding="utf-8", timeout=60,
    )
    manifest = ET.fromstring(xml)
    if manifest.get("package") != APP_ID:
        raise SystemExit(f"Unexpected application ID in {apk}")
    application = manifest.find("application")
    if application is None:
        raise SystemExit(f"No application in {apk}")
    names = {entry.get(ANDROID + "name") for entry in application}
    namespace = "com.openzeekr.wear" if watch else "com.openzeekr.app"
    required = {namespace + ".MainActivity", namespace + (".KeySyncService" if watch else ".wear.PhoneKeySyncService")}
    if not watch:
        required |= {namespace + ".update.AppUpdateActivity", namespace + ".widget.QuickActionWidgetReceiver"}
        if application.get(ANDROID + "name") != namespace + ".App":
            raise SystemExit(f"Application class changed unexpectedly in {apk}")
        authorities = {entry.get(ANDROID + "authorities") for entry in application.findall("provider")}
        if APP_ID + ".fileprovider" not in authorities:
            raise SystemExit(f"Incorrect FileProvider authority in {apk}")
    if not required.issubset(names):
        raise SystemExit(f"Missing component classes in {apk}: {sorted(required - names)}")
    print(f"Verified {'Wear' if watch else 'phone'} identity and component classes: {apk}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apkanalyzer", required=True)
    parser.add_argument("--phone", nargs="+", type=Path, required=True)
    parser.add_argument("--watch", nargs="+", type=Path, required=True)
    args = parser.parse_args()
    for watch, paths in ((False, args.phone), (True, args.watch)):
        for path in paths:
            verify(args.apkanalyzer, path, watch)


if __name__ == "__main__":
    main()
