from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"branding"/"z-more"
A="{http://schemas.android.com/apk/res/android}"
def svg(file,viewbox=None,preserve_colors=False):
    root=ET.parse(file).getroot()
    vb=viewbox or f'0 0 {root.get(A+"viewportWidth")} {root.get(A+"viewportHeight")}'
    def children(node):
        text=""
        for item in node:
            if item.tag=="group":
                tx=item.get(A+"translateX","0");ty=item.get(A+"translateY","0")
                sx=item.get(A+"scaleX","1");sy=item.get(A+"scaleY","1")
                text+=f'<g transform="translate({tx} {ty}) scale({sx} {sy})">'+children(item)+"</g>"
            elif item.tag=="path":
                fill=item.get(A+'fillColor','currentColor') if preserve_colors else 'currentColor'
                if fill=='#00000000': fill='none'
                if fill.startswith('#FF'): fill='#'+fill[3:]
                stroke=item.get(A+'strokeColor','none') if preserve_colors else 'none'
                text+=f'<path fill="{fill}" stroke="{stroke}" stroke-width="{item.get(A+"strokeWidth","0")}" d="{item.get(A+"pathData")}"/>'
        return text
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" aria-hidden="true">{children(root)}</svg>'
mark=svg(ROOT/"core/src/main/res/drawable/ic_logo.xml")
launcher=svg(ROOT/"app/src/main/res/drawable/ic_launcher_foreground.xml","18 18 72 72",preserve_colors=True)
wordmark=svg(ROOT/"core/src/main/res/drawable/z_more_wordmark.xml")
html="""<!doctype html><meta charset="utf-8"><title>Z-MORE branding preview</title>
<style>
*{box-sizing:border-box}body{margin:0;padding:42px;background:#e9eeec;color:#16241e;font:16px Arial,sans-serif}
header{margin-bottom:24px}h1{margin:0 0 8px;font-size:30px}p{margin:0;color:#5d6d64}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:22px}
.card{border-radius:24px;padding:28px;background:white;min-height:325px}
.dark{background:#14201b;color:#f3f8f5}.dark p{color:#9eb3a7}
.title{font-size:12px;letter-spacing:2px;text-transform:uppercase;color:#73867a;margin-bottom:24px}
.wordmark{width:154px;height:140px;margin:0 auto 20px}
.wordmark svg{width:100%;height:100%}
.row{display:flex;align-items:center;gap:22px;margin-top:22px}
.launcher{width:92px;height:92px;background:white;border:1px solid #dce5df;border-radius:23px;overflow:hidden}
.round{border-radius:50%}.launcher svg{width:100%;height:100%}
.badge{width:36px;height:36px;border-radius:11px;background:#1f2825;color:white}
.badge svg{width:100%;height:100%}.notification{width:24px;height:24px;color:#70877a}
.notification svg{width:100%;height:100%}.name{font-size:21px;font-weight:700}
.small{font-size:13px;margin-top:8px;color:#73867a}.footer{margin-top:18px;font-size:13px;color:#73867a}
</style><header><h1>Z-MORE</h1><p>Brand assets • generated from the supplied SVG artwork</p></header><div class="grid">
<div class="card dark"><div class="title">Welcome • dark</div><div class="wordmark">WORDMARK</div><h2>Welcome to Z-MORE</h2><p>Your Zeekr companion</p></div>
<div class="card"><div class="title">Welcome • light</div><div class="wordmark">WORDMARK</div><h2>Welcome to Z-MORE</h2><p>Your Zeekr companion</p></div>
<div class="card"><div class="title">Launcher • symbol only</div><div class="row"><div class="launcher">LAUNCHER</div><div class="launcher round">LAUNCHER</div></div><div class="small">Z-MORE</div><div class="footer">Square and round adaptive icon masks</div></div>
<div class="card dark"><div class="title">Header and notifications • symbol only</div><div class="row"><div class="badge">MARK</div><div class="name">Z-MORE</div></div><div class="row"><div class="notification">MARK</div><p>Z-MORE digital key active</p></div><div class="footer">Compact mark • no lettering inside small icons</div></div>
</div>"""
html=html.replace("WORDMARK",wordmark).replace("LAUNCHER",launcher).replace("MARK",mark)
(OUT/"branding-preview.html").write_text(html,"utf-8")
(OUT/"phone-launcher-preview.svg").write_text(launcher.replace('aria-hidden="true"', 'style="background:white;border-radius:22%"'), "utf-8")
print(OUT/"branding-preview.html")

