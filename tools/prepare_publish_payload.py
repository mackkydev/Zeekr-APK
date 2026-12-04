"""Prepare an explicit source-only payload for the authorized GitHub repository import."""
from pathlib import Path
import json
import hashlib
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '.publish'

def main():
    baseline = json.loads((ROOT / 'tools/source-text-manifest.json').read_text())['files']
    selected = {f['path'] for f in baseline}
    selected.update(f.name for f in ROOT.glob('*.md'))
    for directory in ['app/src', 'core/src', 'wear/src', 'tools', 'docs', 'branding/z-more', '.github']:
        for path in (ROOT / directory).rglob('*'):
            if path.is_file() and path.suffix in {'.kt', '.xml', '.py', '.md', '.tsv', '.svg', '.html', '.yml', '.yaml', '.json'}:
                selected.add(path.relative_to(ROOT).as_posix())
    excluded = {'core/src/main/res/values/secrets_firebase.xml', 'tools/serve_publish_payload.py'}
    files = []
    for path in sorted(selected):
        if path in excluded or '/assets/cars/' in path or '/__pycache__/' in path: continue
        file = ROOT / path
        if not file.exists(): raise SystemExit(f'Missing source file: {path}')
        text = file.read_text(encoding='utf-8')
        if re.search(r'-----BEGIN (?:RSA )?PRIVATE KEY-----\s+[A-Za-z0-9+/=\s]{64,}-----END (?:RSA )?PRIVATE KEY-----', text):
            raise SystemExit(f'Private key material in source: {path}')
        files.append({'path': path, 'mode': '100755' if path == 'gradlew' else '100644', 'type': 'blob', 'content': text})
    binaries = [f for f in json.loads((ROOT / 'tools/source-binaries.json').read_text()) if (ROOT / f['path']).exists()]
    OUT.mkdir(exist_ok=True)
    payload = json.dumps({'files': files, 'binaries': binaries}, ensure_ascii=False, separators=(',', ':'))
    (OUT / 'payload.json').write_text(payload, encoding='utf-8')
    print(json.dumps({'files': len(files), 'binary_files': len(binaries), 'characters': len(payload),
                      'chunks': (len(payload)+29999)//30000, 'sha256': hashlib.sha256(payload.encode()).hexdigest()}))

if __name__ == '__main__':
    main()
