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
    plural_keys = {e.get("name") + ".other" for e in base if e.tag == "plurals" and e.get("translatable") != "false"}
    all_keys = required | plural_keys
    if all_keys != set(translations):
        raise ValueError(f"{module}/{filename}: missing={all_keys-set(translations)}, extra={set(translations)-all_keys}")
    for original in base:
        plural_key = original.get("name", "") + ".other"
        if original.tag == "plurals" and plural_key in plural_keys:
            # Thai uses the CLDR "other" category for every quantity.
            source = original.find("item[@quantity='other']")
            value = translations[plural_key]
            if source is None or Counter(FORMAT.findall("".join(source.itertext()))) != Counter(FORMAT.findall(value)):
                raise ValueError("Plural format argument mismatch: " + plural_key)
            item = ET.Element("plurals", original.attrib)
            ET.SubElement(item, "item", {"quantity": "other"}).text = value.replace("'", "\\'").replace('"', '\\"')
            output.append(item)
            continue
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
