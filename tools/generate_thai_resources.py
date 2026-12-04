"""Regenerate Thai Android resources, preserving format arguments and technical values."""
from pathlib import Path
import copy
import re
from collections import Counter
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ET.register_namespace("tools", "http://schemas.android.com/tools")
FORMAT = re.compile(r"%%|%(?:\d+\$)?(?:\.\d+)?[dsf]")

def read_tsv(path):
    result = {}
    for line in path.read_text("utf-8").splitlines():
        if not line:
            continue
        key, value = line.split("\t", 1)
        if key in result:
            raise ValueError("Duplicate translation: " + key)
        result[key] = value
    return result

def generate(module, filename, dictionary):
    base = ET.parse(ROOT / module / "src/main/res/values" / filename).getroot()
    translations = read_tsv(ROOT / "tools/translations/th" / dictionary)
    output = ET.Element("resources")
    required = {e.get("name") for e in base if e.tag == "string" and e.get("translatable") != "false"}
    if required != set(translations):
        raise ValueError(f"{module}/{filename}: missing={required-set(translations)}, extra={set(translations)-required}")
    for original in base:
        if original.get("name") not in required:
            continue
        item = copy.deepcopy(original)
        value = translations[item.get("name")]
        if value != "~":
            source = "".join(original.itertext())
            if Counter(FORMAT.findall(source)) != Counter(FORMAT.findall(value)):
                raise ValueError("Format argument mismatch: " + item.get("name"))
            for child in list(item):
                item.remove(child)
            item.text = value.replace("'", "\\'").replace('"', '\\"')
        item.tail = None
        output.append(item)
    ET.indent(output, space="    ")
    path = ROOT / module / "src/main/res/values-th" / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(output, encoding="unicode") + "\n", "utf-8")
    print(f"{module}/{filename}: {len(output)} Thai resources")

if __name__ == "__main__":
    generate("app", "strings.xml", "app.tsv")
    generate("app", "strings_studio.xml", "studio.tsv")
    generate("core", "strings.xml", "core.tsv")
    generate("wear", "strings.xml", "wear.tsv")
