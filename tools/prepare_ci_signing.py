"""Decode release signing exclusively from CI secrets. Never print secret values."""
import base64
import os
from pathlib import Path

def property_value(value):
    return value.replace('\\', '\\\\').replace('\n', '\\n').replace('\r', '\\r').replace('=', '\\=').replace(':', '\\:')

def main():
    root = Path(__file__).resolve().parents[1]
    required = ('KEYSTORE_BASE64', 'STORE_PASSWORD', 'KEY_ALIAS', 'KEY_PASSWORD')
    if not all(os.environ.get(k) for k in required):
        raise SystemExit('All four signing secrets must be configured')
    directory = root / '.signing'
    directory.mkdir(mode=0o700, exist_ok=True)
    keystore = directory / 'zmore-release.jks'
    keystore.write_bytes(base64.b64decode(os.environ['KEYSTORE_BASE64'], validate=True))
    keystore.chmod(0o600)
    props = {'storeFile': str(keystore.resolve()), 'storePassword': os.environ['STORE_PASSWORD'],
             'keyAlias': os.environ['KEY_ALIAS'], 'keyPassword': os.environ['KEY_PASSWORD'], 'storeType': 'JKS'}
    path = root / 'keystore.properties'
    path.write_text(''.join(k + '=' + property_value(v) + '\n' for k, v in props.items()), encoding='utf-8')
    path.chmod(0o600)
    print('Stable release signing configured from repository secrets.')

if __name__ == '__main__':
    main()
