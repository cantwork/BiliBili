#!/usr/bin/env python3
"""Reapply this fork's Loon-only and no-skin policy after every upstream merge."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

for pattern in ("*.sgmodule", "*.snippet"):
    for path in ROOT.rglob(pattern):
        if ".git" not in path.parts:
            path.unlink()

plugin = ROOT / "modules/BiliBili.Modified.plugin"
if plugin.exists():
    text = plugin.read_text(encoding="utf-8")
    text = text.replace(
        "https://raw.githubusercontent.com/ClydeTime/BiliBili/main/js/BiliBili.Modified.response.js",
        "https://raw.githubusercontent.com/cantwork/BiliBili/main/js/BiliBili.Modified.response.js",
    )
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

box_path = ROOT / "boxjs/BiliBili.boxjs.json"
if box_path.exists():
    box = json.loads(box_path.read_text(encoding="utf-8"))
    for app in box.get("apps", []):
        if app.get("id") == "BiliBili.Modified.Setting":
            app["name"] = "BiliBili Modified"
            app["script"] = "https://raw.githubusercontent.com/cantwork/BiliBili/main/js/BiliBili.Modified.response.js"
            app["descs_html"] = [
                "设置账户信息及大会员相关展示项。",
                "修改后请点击页面底部的保存。"
            ]
            app["keys"] = [key for key in app.get("keys", []) if not key.endswith(".Skin")]
            app["settings"] = [item for item in app.get("settings", []) if ".Skin." not in item.get("id", "")]
        if app.get("id") == "BiliBili.DailyBonus":
            app["script"] = "https://raw.githubusercontent.com/cantwork/BiliBili/main/js/BiliBiliDailyBonus.js"
    box_path.write_text(json.dumps(box, ensure_ascii=False, indent="\t") + "\n", encoding="utf-8")

readme = """# BiliBili（Loon 专用）

这是基于 [ClydeTime/BiliBili](https://github.com/ClydeTime/BiliBili) 修改的个人分支，仅保留 **Loon** 配置。已移除 Surge、Quantumult X（QX）适配，以及皮肤/加载动画相关功能。

## 功能模块

| 模块 | 作用 |
| --- | --- |
| **BiliBiliDailyBonus** | 每日任务、Cookie 获取；可选大会员积分任务。此分支已按个人使用习惯跳过普通观看任务和自动投币。 |
| **BiliBiliCatchCookie** | 获取共享 Cookie。 |
| **BiliBili.Modified** | 修改个人账户信息及大会员相关响应展示；不包含皮肤功能。 |
| **BiliBili.Series** | 搜索、动态内容优化及广告过滤等规则。 |

各模块按需安装，不需要全部启用。

## 在 Loon 中安装

在 Loon 的插件管理中添加以下链接：

- [每日任务与 Cookie](https://raw.githubusercontent.com/cantwork/BiliBili/main/modules/BiliBiliDailyBonus.plugin)
- [共享 Cookie 获取](https://raw.githubusercontent.com/cantwork/BiliBili/main/modules/BiliBiliCatchCookie.plugin)
- [账户与会员信息修改](https://raw.githubusercontent.com/cantwork/BiliBili/main/modules/BiliBili.Modified.plugin)
- [搜索、动态优化与广告过滤](https://raw.githubusercontent.com/cantwork/BiliBili/main/modules/BiliBili.Series.plugin)

启用需要响应脚本的模块时，按 Loon 提示配置 HTTPS 解密，并将对应域名加入 MITM。各插件所需域名已写在插件文件的 MITM 段中。

## 每日任务设置

每日任务模块默认在每天 07:30 执行。可在 Loon 插件参数中调整执行时间，以及 APP Cookie、扫码 Cookie 和大会员积分任务开关。

- APP Cookie 与扫码 Cookie 两种获取方式不要同时启用。
- BoxJS 可用于调整每日任务的投币次数等脚本参数（本分支默认不执行自动投币）。
- 普通观看任务和自动投币调用已在本分支跳过；上游更新后会由同步脚本继续应用这些本地调整。

## 上游同步与本地修改

- 上游仓库：[ClydeTime/BiliBili](https://github.com/ClydeTime/BiliBili)
- 本仓库通过 GitHub Actions 定期合并上游更新，并在合并后重新应用本分支的清理规则。
- 冲突时优先保留本地版本；同一代码区块发生冲突时，可能需要人工检查上游的新功能是否值得移植。

## 说明

这是个人维护的 Loon 分支，功能和参数以仓库当前插件、脚本为准。上游说明、旧皮肤列表以及 Surge/QX 的使用说明不适用于本分支。
"""
(ROOT / "README.md").write_text(readme, encoding="utf-8")
