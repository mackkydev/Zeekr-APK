"""Restore exact upstream rendered car layers locally; they are not committed as source."""
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
URL = 'https://github.com/borconi/openzeekr/releases/download/v0.3.1/openzeekr-0.3.1.apk'
SHA256 = '82eacbb39ea3ce5acc9d702f7ceed52670e3efd39ec36cf74bff43d6a9b6ddff'

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--apk', type=Path)
    args = parser.parse_args()
    apk = args.apk or ROOT / 'build/upstream/openzeekr-0.3.1.apk'
    if not apk.exists():
        if args.apk: raise SystemExit('APK not found')
        apk.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL, timeout=120) as response, apk.open('wb') as output:
            total = 0
            while block := response.read(1024 * 1024):
                total += len(block)
                if total > 100_000_000: raise SystemExit('Unexpected upstream APK size')
                output.write(block)
    if hashlib.sha256(apk.read_bytes()).hexdigest() != SHA256:
        raise SystemExit('Upstream APK checksum mismatch')
    count = 0
    with zipfile.ZipFile(apk) as archive:
        for name in archive.namelist():
            if not name.startswith('assets/cars/') or name.endswith('/'): continue
            relative = PurePosixPath(name).relative_to('assets')
            if '..' in relative.parts or '\\' in str(relative): raise SystemExit('Invalid asset path')
            target = ROOT / 'app/src/main/assets' / str(relative)
            data = archive.read(name)
            if target.exists() and target.read_bytes() != data: raise SystemExit('Modified car asset would be overwritten')
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            count += 1
    if count != 3235: raise SystemExit('Unexpected car asset inventory')
    print(f'Restored {count} car imagery/manifest files from SHA256-verified upstream APK.')

if __name__ == '__main__':
    main()
