# haos-meta

`spt11cn/haos` 自建 HAOS 镜像的 **版本源**。

`stable.json` 由 `scripts/gen.py` 生成：以官方 `version.home-assistant.io/stable.json`
为底，只覆盖三处 ——

| 字段 | 改成什么 |
|---|---|
| `hassos.generic-aarch64` | 我们最新发布的 OS 版本 |
| `ota` | `https://github.com/spt11cn/haos/releases/download/{version}/haos_{board}-{version}.raucb` |
| `images.supervisor` | `ghcr.io/spt11cn/{arch}-hassio-supervisor` |

`supervisor` 字段冻结在 `supervisor-version.txt`，防止 Supervisor 自更新把版本源的补丁覆盖掉。

取用地址（GitHub Pages）：`https://spt11cn.github.io/haos-meta/stable.json`

刷新：`.github/workflows/refresh.yml`，每 6 小时一次，也可手动 dispatch。
