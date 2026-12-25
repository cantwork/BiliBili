#!/usr/bin/env python3
"""Keep this fork Loon-only and remove BiliBili skin rewriting after each upstream merge."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Surge uses .sgmodule; Quantumult X uses .snippet. Loon .plugin files remain.
for pattern in ("*.sgmodule", "*.snippet"):
    for path in ROOT.rglob(pattern):
        if ".git" not in path.parts:
            path.unlink()

plugin = ROOT / "modules/BiliBili.Modified.plugin"
if plugin.exists():
    text = plugin.read_text(encoding="utf-8")
    text = text.replace("#!name=📺 BiliBili: 👘 Modified", "#!name=📺 BiliBili: Modified")
    text = text.replace("#!desc=哔哩哔哩：👘 皮肤", "#!desc=哔哩哔哩：账户与会员信息")
    text = "\n".join(
        line for line in text.splitlines()
        if "BiliBili.Modified.x.resource.show.skin" not in line
    ) + "\n"
    plugin.write_text(text, encoding="utf-8")

def remove_object_property(source: str, key: str) -> str:
    pattern = re.compile(r"""(["'])""" + re.escape(key) + r"""\1\s*:\s*\{""")
    while True:
        match = pattern.search(source)
        if not match:
            return source
        opening = source.find("{", match.start())
        depth = 0
        quote = None
        escaped = False
        closing = None
        for index in range(opening, len(source)):
            char = source[index]
            if quote:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == quote:
                    quote = None
                continue
            if char in ("'", '"') or char == chr(96):
                quote = char
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    closing = index
                    break
        if closing is None:
            raise ValueError(f"Unclosed object property: {key}")
        after = closing + 1
        while after < len(source) and source[after].isspace():
            after += 1
        if after < len(source) and source[after] == ",":
            source = source[:match.start()] + source[after + 1:]
        else:
            source = source[:match.start()] + source[closing + 1:]

js_path = ROOT / "js/BiliBili.Modified.response.js"
if js_path.exists():
    source = js_path.read_text(encoding="utf-8")
    source = re.sub(
        r'case "x/resource/show/skin":\s*// 皮肤页[\s\S]*?body\.data = data;\s*break;\s*',
        "",
        source,
    )
    source = remove_object_property(source, "Skin")
    js_path.write_text(source, encoding="utf-8")
    if re.search(r'x/resource/show/skin|user_equip|load_equip', source, re.I):
        raise SystemExit("Skin-related code remains in BiliBili.Modified.response.js")

db_path = ROOT / "database/BiliBili.Modified.json"
if db_path.exists():
    database = json.loads(db_path.read_text(encoding="utf-8"))
    database.get("Settings", {}).pop("Skin", None)
    database.get("Configs", {}).pop("Skin", None)
    db_path.write_text(json.dumps(database, ensure_ascii=False, indent="\t") + "\n", encoding="utf-8")
