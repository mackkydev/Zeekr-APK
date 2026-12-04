"""Recover the APK's exact car imagery for rebuilding and export it with provenance.

The APK contains rendered layers and turntable frames, not editable 3D geometry.
No mesh is reconstructed or fabricated by this script.
"""
from pathlib import Path, PurePosixPath
import collections
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
APK = ROOT.parent / 'openzeekr-0.3.1.apk'
OUT = ROOT.parent / 'exports'
EXPECTED = '82eacbb39ea3ce5acc9d702f7ceed52670e3efd39ec36cf74bff43d6a9b6ddff'

def main():
    digest = hashlib.sha256(APK.read_bytes()).hexdigest()
    if digest != EXPECTED:
        raise ValueError('Unexpected APK SHA256; refusing to label this as the reviewed baseline')
    OUT.mkdir(exist_ok=True)
    assets = ROOT / 'app/src/main/assets'
    files = []
    models = {}
    with zipfile.ZipFile(APK) as source, zipfile.ZipFile(OUT / 'Zeekr-car-visual-assets.zip', 'w') as archive:
        all_names = source.namelist()
        meshes = [n for n in all_names if PurePosixPath(n).suffix.lower() in
                  {'.glb', '.gltf', '.obj', '.fbx', '.blend', '.dae', '.stl', '.3ds', '.ply', '.usdz'}]
        for name in all_names:
            if not name.startswith('assets/cars/') or name.endswith('/'):
                continue
            relative = PurePosixPath(name).relative_to('assets')
            if relative.is_absolute() or '..' in relative.parts or '\\' in str(relative):
                raise ValueError('Unsafe archive path')
            data = source.read(name)
            target = assets.joinpath(*relative.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists() and target.read_bytes() != data:
                raise ValueError(f'Refusing to overwrite modified asset {relative}')
            target.write_bytes(data)
            archive.writestr(str(relative), data)
            files.append({'path': str(relative), 'size': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
            if name.endswith('/manifest.json'):
                manifest = json.loads(data)
                models[relative.parent.name] = {'canvas': manifest.get('canvas'),
                    'steps': manifest.get('steps'), 'spin_frames': manifest.get('spin', {}).get('count', 0)}
        inventory = {'source_apk': APK.name, 'source_sha256': digest,
                     'geometry_files_in_apk': meshes, 'models': models, 'files': files}
        inventory_text = json.dumps(inventory, ensure_ascii=False, indent=2)
        archive.writestr('asset-inventory.json', inventory_text)
        readme = '''# ชุดภาพรถที่ส่งออกจาก OpenZeekr 0.3.1

ชุดนี้เป็นภาพ WebP/PNG ที่เรนเดอร์จากโมเดล 3D ไว้แล้ว พร้อม JSON กำหนดตำแหน่งและลำดับชั้นภาพ
ไม่ใช่โมเดล 3D ที่แก้รูปทรงได้ และไม่สามารถเปิดเป็นตัวรถแบบ mesh ใน Blender ได้โดยตรง
ไม่พบไฟล์ GLB, GLTF, OBJ, FBX, BLEND, DAE, STL, 3DS, PLY หรือ USDZ ใน APK ทั้งไฟล์
Hero3d.kt ใช้ BitmapFactory อ่านภาพเหล่านี้เพื่อประกอบแอนิเมชันและการหมุนตามเฟรม

มีรถ 001, 7GT, 7X, 9X และ X ใน cars/hero3d/<รุ่น>/
manifest.json กำหนด canvas, layers, parts และ spin; body_w/body_k เป็นภาพสีอ่อน/ดำสำหรับคำนวณสีรถ
เก็บชื่อและเนื้อไฟล์เดิมทุกไฟล์ พร้อม SHA256 ใน asset-inventory.json
ไฟล์ภาพถูกคืนไว้ใน app/src/main/assets/cars ของซอร์ส Z-MORE เพื่อให้การสร้าง APK ใช้ภาพเดิมได้

หากต้องการโมเดลจริง ต้องใช้ไฟล์ต้นฉบับจากผู้สร้าง หรือสร้างโมเดลใหม่จากภาพอ้างอิง
สิทธิ์ของภาพรถไม่ได้รับการยืนยันจากการตรวจ APK นี้ โปรดตรวจสิทธิ์ก่อนนำไปเผยแพร่แยกต่างหาก
'''
        archive.writestr('README-TH.md', readme)
    (OUT / 'car-asset-inventory.json').write_text(inventory_text, encoding='utf-8')
    (OUT / 'CAR-ASSETS-TH.md').write_text(readme, encoding='utf-8')
    print(json.dumps({'asset_count': len(files), 'types': dict(collections.Counter(
        PurePosixPath(f['path']).suffix for f in files)), 'models': models,
        'geometry_files': meshes, 'zip_bytes': (OUT / 'Zeekr-car-visual-assets.zip').stat().st_size}))

if __name__ == '__main__':
    main()
