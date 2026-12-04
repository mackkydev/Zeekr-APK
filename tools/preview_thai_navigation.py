from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"branding/z-more"
icons={
"กุญแจ":'<circle cx="7.5" cy="9" r="4"/><path d="m10.5 12 8 8 2-2-2-2 2-2-2-2-2 2"/>',
"ความปลอดภัย":'<path d="m12 3 8 3v6c0 5-4 8-8 10-4-2-8-5-8-10V6Z"/><path d="m8 12 3 3 5-6"/>',
"รถ":'<path d="m4 10 2-6h12l2 6v9h-3v-3H7v3H4Z"/><path d="M4 10h16"/><circle cx="7.5" cy="13" r="1"/><circle cx="16.5" cy="13" r="1"/>',
"กำหนดเวลา":'<rect x="4" y="5" width="16" height="16" rx="2"/><path d="M4 10h16M8 3v4m8-4v4M8 14h2m4 0h2m-8 4h2m4 0h2"/>',
"ตั้งค่า":'<path d="m9 3-1 3-3 1 1 3-2 2 2 2-1 3 3 1 1 3h6l1-3 3-1-1-3 2-2-2-2 1-3-3-1-1-3Z"/><circle cx="12" cy="12" r="3"/>'
}
def icon(name):return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round">'+icons[name]+"</svg>"
mark=(OUT/"logoZmore.svg").read_text("utf-8")
mark=mark[mark.index("<svg"):]
def phone(width,dark=False):
    nav="".join('<div class="item '+("vehicle" if k=="รถ" else "")+'"><div class="bubble">'+icon(k)+'</div><span>'+k+"</span></div>" for k in icons)
    return f'<section><p class="size">{width} px · '+("โหมดมืด" if dark else "โหมดสว่าง")+f'</p><div class="phone '+("dark" if dark else "")+f'" style="width:{width}px"><div class="status">9:41 <span>••• ▰</span></div><div class="header"><div class="brand">'+mark+'</div><div><b>Z-MORE</b><small>Zeekr ของฉัน</small></div><div class="online">BLE · คลาวด์</div></div><main><div class="hero"><div class="pill">จอดอยู่</div><div class="car">'+icon("รถ")+'</div><h2>พร้อมออกเดินทาง</h2><p>แบตเตอรี่ <strong>82%</strong> · วิ่งได้ 410 กม.</p></div><div class="card"><b>สถานะรถ</b><div class="row"><span>เซ็นทรัลล็อก</span><strong>ล็อกแล้ว</strong></div><div class="row"><span>อุณหภูมิภายใน</span><strong>24°C</strong></div></div><div class="card"><b>ภาษา</b><div class="language"><span>ตามระบบ</span><strong>ไทย</strong><span>English</span></div></div></main><nav>'+nav+'</nav><div class="gesture"><i></i></div></div></section>'
html='''<!doctype html><meta charset="utf-8"><title>Z-MORE Thai navigation preview</title>
<style>
*{box-sizing:border-box}body{margin:0;padding:30px 34px;background:#e7eeea;color:#192b22;font:14px Tahoma,Arial,sans-serif}
h1{margin:0 0 8px;font-size:26px}body>p{margin:0;color:#5f7569}.phones{display:flex;gap:24px;justify-content:center;margin-top:20px}.size{text-align:center;color:#5f7569;font-size:12px}
.phone{--bg:#f4f8f5;--surface:#fff;--text:#1e3026;--muted:#6b7e72;--accent:#1f7357;--tint:#e3f1e8;background:var(--bg);color:var(--text);border:1px solid #c8d6cc;border-radius:28px;overflow:hidden;box-shadow:0 14px 38px #254a2e18;min-height:644px;display:flex;flex-direction:column}
.dark{--bg:#121e17;--surface:#1c2b22;--text:#f1f7f3;--muted:#a1b3a7;--accent:#a4fb9e;--tint:#2a4330;border-color:#344a3a}
.status{padding:15px 18px 8px;font:11px Arial;display:flex;justify-content:space-between}
.header{display:flex;align-items:center;gap:9px;padding:12px 14px}.header b{font-size:16px}.header small{display:block;font-size:10px;color:var(--muted);margin-top:4px}
.brand{width:30px;height:30px;flex:none;color:var(--text)}.brand svg{width:100%;height:100%}.brand svg polygon{fill:currentColor}
.online{font:9px Arial;margin-left:auto;color:var(--accent);padding:6px;border-radius:20px;background:var(--tint)}
main{padding:6px 14px 12px;flex:1}.hero{border-radius:20px;padding:16px;text-align:center;background:linear-gradient(135deg,var(--surface),var(--tint))}
.pill{text-align:left;font-size:11px;color:var(--muted)}.car{width:110px;height:92px;margin:12px auto 4px;color:var(--accent)}svg{width:100%;height:100%}
h2{font-size:17px;margin:4px 0 9px}.hero p{font-size:11px;color:var(--muted);margin:0}.hero strong{color:var(--accent)}
.card{padding:14px;border-radius:18px;background:var(--surface);margin-top:12px;font-size:12px}.row{display:flex;justify-content:space-between;margin-top:14px;color:var(--muted)}.row strong{color:var(--text);font-weight:normal}
.language{display:flex;gap:6px;margin-top:12px;border-radius:12px;background:var(--bg);padding:4px;text-align:center;font-size:11px}.language>*{flex:1;padding:7px 0}.language strong{border-radius:9px;background:var(--tint);color:var(--accent)}
nav{display:flex;align-items:flex-end;background:var(--surface);padding:7px 4px 3px;border-top:1px solid #88a88e25}
.item{min-width:0;flex:1;text-align:center;padding:4px 2px;color:var(--muted)}.bubble{width:42px;height:42px;display:flex;align-items:center;justify-content:center;margin:0 auto 5px}.bubble svg{width:23px;height:23px}.item span{display:block;white-space:nowrap;font-size:11px}
.vehicle .bubble{width:64px;height:64px;border-radius:50%;background:var(--accent);border:5px solid var(--tint);box-shadow:0 0 0 1px var(--tint);color:var(--surface)}.vehicle .bubble svg{width:29px;height:29px}.vehicle span{font-weight:bold;color:var(--text);font-size:12px}
.gesture{background:var(--surface);padding:9px 0 8px}.gesture i{display:block;width:100px;height:4px;background:var(--text);border-radius:4px;margin:auto}
footer{font-size:12px;color:#5f7569;text-align:center;margin-top:20px}
</style><h1>Z-MORE · ภาษาไทยและเมนูล่าง 5 รายการ</h1><p>กุญแจ → ความปลอดภัย → รถ → กำหนดเวลา → ตั้งค่า</p><div class="phones">'''
html+=phone(320)+phone(360)+phone(412,True)
html+='</div><footer>ภาพตัวอย่างการจัดวาง · ข้อมูลรถตัวอย่าง · อัปเดตและ Android Auto อยู่ภายในตั้งค่า</footer>'
(OUT/"navigation-th-preview.html").write_text(html,"utf-8")
print(OUT/"navigation-th-preview.html")
