"""Create a persistent local signing key. Private material stays in gitignored .signing/."""
from pathlib import Path
import base64
import json
import os
import secrets
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / '.signing'

def main():
    DIRECTORY.mkdir(exist_ok=True)
    key = DIRECTORY / 'zmore-release.jks'
    credentials = DIRECTORY / 'github-secrets.json'
    if key.exists() or credentials.exists():
        if key.exists() and credentials.exists():
            print('Existing release key retained; not rotating the update signing identity.')
            return
        raise SystemExit('Incomplete existing signing setup; refusing to overwrite key material')
    password = secrets.token_urlsafe(36)
    child_env = dict(os.environ, ZMORE_KEY_PASSWORD=password)
    keytool = Path.home() / '.jdks/jdk-17.0.20.1+1/bin/keytool.exe'
    result = subprocess.run([str(keytool), '-genkeypair', '-noprompt', '-storetype', 'JKS', '-keystore', str(key),
        '-alias', 'zmore-release', '-keyalg', 'RSA', '-keysize', '3072', '-validity', '10000',
        '-dname', 'CN=Z-MORE, O=Z-MORE, C=TH', '-storepass:env', 'ZMORE_KEY_PASSWORD', '-keypass:env', 'ZMORE_KEY_PASSWORD'],
        env=child_env, capture_output=True)
    if result.returncode:
        raise SystemExit('keytool failed; no secret values were printed')
    values = {'ZMORE_KEYSTORE_BASE64': base64.b64encode(key.read_bytes()).decode(),
              'ZMORE_STORE_PASSWORD': password, 'ZMORE_KEY_ALIAS': 'zmore-release', 'ZMORE_KEY_PASSWORD': password}
    credentials.write_text(json.dumps(values), encoding='utf-8')
    print('Created stable Z-MORE release signing key in the local ignored signing folder.')

if __name__ == '__main__':
    main()
