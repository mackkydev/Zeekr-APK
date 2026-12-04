"""Create a local-only copy helper for the four GitHub Actions signing secrets."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]

def main():
    directory = ROOT / '.signing'
    values = json.loads((directory / 'github-secrets.json').read_text(encoding='utf-8'))
    page = '''<!doctype html><meta charset="utf-8"><title>Z-MORE signing setup</title>
<style>body{font:16px Arial,sans-serif;max-width:850px;margin:40px auto;padding:20px;background:#edf3ef;color:#1a3025}section{padding:20px;margin:14px 0;background:white;border-radius:16px}button,a{margin:8px 10px 0 0;padding:10px 16px}code{font-size:17px}p{line-height:1.7}#status{color:#17623e}</style>
<h1>ตั้งค่ากุญแจเซ็น Z-MORE</h1><p>เพิ่ม Repository secret ทั้ง 4 รายการในรีโป mackkydev/Zeekr-APK โดยคัดลอกชื่อไปช่อง Name และคัดลอกค่าไปช่อง Secret แล้วกด Add secret<br>ไฟล์นี้อ่านข้อมูลจากกุญแจที่สร้างในเครื่อง ไม่มีการส่งข้อมูลอัตโนมัติ ให้เก็บไฟล์นี้และโฟลเดอร์ .signing เป็นส่วนตัว</p>
<a href="https://github.com/mackkydev/Zeekr-APK/settings/secrets/actions/new" target="_blank" rel="noopener">เปิดหน้าเพิ่ม Secret ของ GitHub</a><div id="cards"></div><p id="status"></p>
<p>หลังเพิ่มครบแล้ว ไปหน้า Actions เลือก Build and publish Z-MORE และกด Run workflow เพื่อสร้าง APK ที่เซ็นด้วยกุญแจนี้ รุ่นต่อไปใช้กุญแจเดิมอัตโนมัติ</p>
<script>const values=VALUES;
async function copy(value){try{await navigator.clipboard.writeText(value)}catch(e){const t=document.createElement('textarea');t.value=value;document.body.append(t);t.select();document.execCommand('copy');t.remove()}document.querySelector('#status').textContent='คัดลอกแล้ว'}
for(const [name,value] of Object.entries(values)){const s=document.createElement('section');const title=document.createElement('code');title.textContent=name;s.append(title,document.createElement('br'));for(const [label,text] of [['คัดลอกชื่อ',name],['คัดลอกค่า Secret',value]]){const b=document.createElement('button');b.textContent=label;b.onclick=()=>copy(text);s.append(b)}document.querySelector('#cards').append(s)}
</script>'''.replace('VALUES', json.dumps(values))
    (directory / 'setup-github-secrets.html').write_text(page, encoding='utf-8')
    print('Created local signing-secret setup page; values were not printed.')

if __name__ == '__main__':
    main()
