#!/usr/bin/env python3
"""生成我们自己的 stable.json（Supervisor 的版本源）。

做法：取官方 stable.json 作为底，只改三处
  1. hassos.generic-aarch64  -> 我们最新发布的 OS 版本
  2. ota                     -> 指向我们 GitHub Release 的模板
  3. images.supervisor       -> 指向我们派生镜像的模板
另外把 supervisor 字段冻结成我们派生镜像的版本，避免 Supervisor 自更新
把补丁覆盖掉。

版本号取自 spt11cn/haos 最新一个「资产名符合 haos_generic-aarch64-<x.y>.raucb」的 Release。
"""
import json
import os
import re
import sys
import urllib.request

OFFICIAL = "https://version.home-assistant.io/stable.json"
OUR_REPO = "spt11cn/haos"
BOARD = "generic-aarch64"
REGISTRY_IMAGE = "ghcr.io/spt11cn/{arch}-hassio-supervisor"
OTA_TEMPLATE = (
    "https://github.com/spt11cn/haos/releases/download/"
    "{version}/haos_{board}-{version}.raucb"
)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "stable.json")
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"Accept": "application/vnd.github+json", "User-Agent": "wg-meta"}
    )
    if TOKEN and "api.github.com" in url:
        req.add_header("Authorization", "Bearer " + TOKEN)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def find_latest_os_version():
    """在新发布的 Release 里找带正确资产名的那一个，返回版本号。"""
    rels = fetch_json(f"https://api.github.com/repos/{OUR_REPO}/releases?per_page=40")
    pat = re.compile(rf"^haos_{re.escape(BOARD)}-(\d+(?:\.\d+)+)\.raucb$")
    for rel in rels:
        if rel.get("draft"):
            continue
        for asset in rel.get("assets", []):
            m = pat.match(asset["name"])
            if m:
                return m.group(1), rel["tag_name"]
    raise SystemExit(f"在 {OUR_REPO} 的 Release 里没找到 haos_{BOARD}-<ver>.raucb")


def main():
    os_version, tag = find_latest_os_version()
    with open(os.path.join(HERE, "..", "supervisor-version.txt"), encoding="utf-8") as f:
        sup_version = f.read().strip()

    data = fetch_json(OFFICIAL)

    # 关键：只动我们自己的板型，其它板型保持官方值（不影响别人，也不误导自己）
    data.setdefault("hassos", {})[BOARD] = os_version
    data["ota"] = OTA_TEMPLATE
    data.setdefault("images", {})["supervisor"] = REGISTRY_IMAGE
    data["supervisor"] = sup_version

    # 自检：结构必须能被 Supervisor 解析（updater.py 里这些键是硬要求的）
    for key in ("channel", "supervisor", "homeassistant", "hassos", "ota",
                "cli", "dns", "audio", "observer", "multicast", "images"):
        if key not in data:
            raise SystemExit(f"生成的 JSON 缺少必需键: {key}")
    if data["channel"] != "stable":
        raise SystemExit(f"channel 必须是 stable，实际 {data['channel']}")
    for key in ("core", "supervisor", "cli", "audio", "dns", "observer", "multicast"):
        if key not in data["images"]:
            raise SystemExit(f"images 缺少 {key}")

    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"OS 版本   : {os_version} (来自 tag {tag})")
    print(f"Supervisor: {sup_version}")
    print(f"ota       : {data['ota']}")
    print(f"images.sup: {data['images']['supervisor']}")
    print(f"已写入    : {OUT}")


if __name__ == "__main__":
    main()
