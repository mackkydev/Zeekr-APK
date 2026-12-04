"""Generate Android vector branding from the supplied Z-MORE SVG artwork."""
from pathlib import Path
import re, shutil, xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "branding" / "z-more"
ANDROID = "http://schemas.android.com/apk/res/android"
ET.register_namespace("android", ANDROID)

def a(name):
    return "{" + ANDROID + "}" + name

def geometry(svg):
    root = ET.parse(svg).getroot()
    width, height = [float(v) for v in root.attrib["viewBox"].split()[2:]]
    paths = []
    for node in root.iter():
        if node.get("transform"):
            raise ValueError("Unconverted SVG transform")
        kind = node.tag.rsplit("}", 1)[-1]
        if kind == "path":
            paths.append(node.attrib["d"])
        elif kind == "polygon":
            values = re.findall(r"[-+]?(?:\d*\.)?\d+(?:[eE][-+]?\d+)?", node.attrib["points"])
            if len(values) % 2:
                raise ValueError("Invalid polygon")
            paths.append("M" + ",".join(values[:2]) + " " +
                         " ".join("L" + ",".join(values[i:i+2]) for i in range(2, len(values), 2)) + " Z")
    return width, height, paths

def vector(path, paths, viewport=(108,108), dimensions=(108,108), transform=None):
    node = ET.Element("vector", {
        a("width"): f"{dimensions[0]}dp", a("height"): f"{dimensions[1]}dp",
        a("viewportWidth"): str(viewport[0]), a("viewportHeight"): str(viewport[1]),
    })
    parent = node
    if transform:
        scale, tx, ty = transform
        parent = ET.SubElement(node, "group", {
            a("scaleX"): str(scale), a("scaleY"): str(scale),
            a("translateX"): str(tx), a("translateY"): str(ty),
        })
    for data in paths:
        ET.SubElement(parent, "path", {a("fillColor"): "#FFFFFFFF", a("pathData"): data})
    ET.indent(node, space="    ")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('<?xml version="1.0" encoding="utf-8"?>\n' +
                    ET.tostring(node, encoding="unicode") + "\n", encoding="utf-8")

def phone_icon():
    """Preserve the supplied phone artwork, including its open grey polyline."""
    svg = ET.parse(ART / 'logo-zeekrW.svg').getroot()
    styles = {}
    for element in svg.iter():
        if element.tag.rsplit('}', 1)[-1] == 'style':
            for name, declarations in re.findall(r'\.([\w-]+)\s*\{([^}]+)\}', element.text or ''):
                styles[name] = dict(re.findall(r'([\w-]+)\s*:\s*([^;]+)', declarations))
    for monochrome in (False, True):
        node = ET.Element('vector', {a('width'): '108dp', a('height'): '108dp',
            a('viewportWidth'): '108', a('viewportHeight'): '108'})
        scale = 46 / 646.87
        group = ET.SubElement(node, 'group', {a('scaleX'): str(scale), a('scaleY'): str(scale),
            a('translateX'): str(54 - 444.795 * scale), a('translateY'): str(54 - 389.575 * scale)})
        for element in svg.iter():
            if element.get('transform'):
                raise ValueError('Unconverted phone-icon transform')
            kind = element.tag.rsplit('}', 1)[-1]
            if kind not in ('path', 'polygon', 'polyline'):
                continue
            style = styles[element.attrib['class']]
            if kind == 'path':
                data = element.attrib['d']
            else:
                pts = re.findall(r'[-+]?(?:\d*\.)?\d+', element.attrib['points'])
                assert len(pts) % 2 == 0
                data = 'M' + ','.join(pts[:2]) + ' ' + ' '.join(
                    'L' + ','.join(pts[i:i+2]) for i in range(2, len(pts), 2))
                if kind == 'polygon':
                    data += ' Z'
            attrs = {a('pathData'): data, a('fillColor'): '#00000000' if style.get('fill') == 'none'
                else ('#FFFFFFFF' if monochrome else style.get('fill', '#000000'))}
            if 'stroke' in style:
                attrs[a('strokeColor')] = '#FFFFFFFF' if monochrome else style['stroke']
                attrs[a('strokeWidth')] = style['stroke-width'].removesuffix('px')
                attrs[a('strokeLineJoin')] = 'miter'
                attrs[a('strokeMiterLimit')] = style.get('stroke-miterlimit', '4')
            ET.SubElement(group, 'path', attrs)
        ET.indent(node, space='    ')
        filename = 'ic_launcher_monochrome.xml' if monochrome else 'ic_launcher_foreground.xml'
        (ROOT / 'app/src/main/res/drawable' / filename).write_text(
            '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(node, encoding='unicode') + '\n', encoding='utf-8')
    vector(ROOT / 'app/src/main/res/drawable/ic_launcher_background.xml',
           ['M0,0h108v108h-108z'])

def main():
    ART.mkdir(parents=True, exist_ok=True)
    for filename in ("logoZmore.svg", "logoZmore-Text.svg", "logo-zeekrW.svg"):
        source = ROOT.parent / filename
        if source.exists():
            shutil.copyfile(source, ART / filename)
    _, _, mark = geometry(ART / "logoZmore.svg")
    width, height, wordmark = geometry(ART / "logoZmore-Text.svg")
    # Keep all corners of the square symbol inside the adaptive-icon safe circle.
    for module in ("wear",):
        vector(ROOT / module / "src/main/res/drawable/ic_launcher_foreground.xml",
               mark, transform=(0.05, 29, 29))
    phone_icon()
    # Small badges and Android status-bar notifications use the symbol only.
    vector(ROOT / "core/src/main/res/drawable/ic_logo.xml", mark,
           viewport=(1000,1000), transform=(0.84,80,80))
    # Larger welcome artwork uses the supplied symbol + wordmark. Compose applies the theme tint.
    vector(ROOT / "core/src/main/res/drawable/z_more_wordmark.xml", wordmark,
           viewport=(int(width),int(height)), dimensions=(220,200))
    print("Generated phone icon, watch icon, badge and welcome wordmark from supplied SVG artwork.")

if __name__ == "__main__":
    main()

