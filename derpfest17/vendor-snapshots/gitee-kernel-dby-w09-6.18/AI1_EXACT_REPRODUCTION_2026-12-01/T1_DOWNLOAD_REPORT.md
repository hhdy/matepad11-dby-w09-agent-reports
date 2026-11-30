# T1 下载与抽取报告（2026-12-01）

范围：任务书 §3.2（Linaro RB5 vendor）全流程 + 一项上一轮遗留问题的更正。
所有数值可在 `raw/` 下复算。

## 1. 两个 super.img.gz 的鉴别

上一轮（AI3/AI4 期间）对同一 URL 存在两份本地副本，本轮逐一份鉴别：

| 文件 | 来源 | bytes | sha256 | gzip -t | 处置 |
|---|---|---|---|---|---|
| `D:/Downloads/super.img.gz` | 单连接 `curl -L -C -`（上一轮 C_LINARO_DL.log 记录） | 784,269,226 | `07eae627c16ef33c084a290d8530dac4ad7232e919f618f6d5f1824112c13341` | **PASS** | 采用为 T1 输入 |
| `_rb5run/dl/super.img.gz` | 8 MiB × 94 分片 fanout 拼装（`_rb5run/dl/resume.log` 记录 `chunks_bad=0`） | 784,269,226 | `4a3a9c4190effe828bd8ad7c7c791678fca2b59c893a8eb95e202b291adf681d` | **FAIL**：`invalid compressed data--format violated` | **隔离**，不删除、不复用 |

要点：分片级 `chunks_bad=0` 与整体 `gzip -t FAIL` 并存——fanout 拼装在分片粒度上全部"成功"，整体仍是坏的。这正是任务书 §3.2 禁止复用它的原因，本轮以实测证据坐实。

## 2. 解压与 vendor_a 裁取

- `gzip -d` → `D:/Downloads/super_rb5_a15.img`，974,123,376 B（android-sparse），逻辑尺寸 12,437,225,472 B，sha256 `0f2bdb085f6c6c909634a4a382f9f85df070c1f4ba228a97ae1520cac4cb70ad`。
- LP 几何沿用上一轮 `_ai3t/raw/C_RB5_SUPER_LP.txt`（metadata@12288、v10.2、12 个 A/B 分区），vendor_a extent：偏移 612,368,384、长 94,855,168。
- 裁取用纯 Python（sparse 读取器 `_nd30/lp_read.py`），1 MiB 分段循环写出，`raw/T1_RB5_VENDOR_CARVE.txt` 含全程输出：
  - `written_bytes=94855168`
  - `sha256=623389ba9949b920f0aedf63606c5ea2c1a1a0a728f66a88e871cce8b9bb4f87`（与上一轮独立解析同值，交叉一致）
  - `magic_at_1024=e0f5e1e2`（EROFS）
  - EROFS 超级块：块 4096、inode 834、uuid `2b96c5971e2f5ee19851c4a9fa9de36e`
- 输出落位：`_ai6t/repro/build/T1/rb5/vendor_a.img`（隔离构建根内，钉定克隆不受影响）。该文件是厂商二进制，**不上传**。

## 3. vendor 身份核验（镜像内 build.prop 原文）

```
ro.product.vendor.brand=Android
ro.product.vendor.device=db845c
ro.vendor.build.fingerprint=Android/db845c/db845c:VanillaIceCream/AP3A.240905.015.A2/eng.sumit.00000000.000000:userdebug/test-keys
ro.vendor.build.id=AP3A.240905.015.A2
ro.vendor.build.date.utc=1725437289        (2024-09-04)
ro.vendor.build.version.release=14
ro.vendor.build.version.release_or_codename=VanillaIceCream
ro.vendor.build.version.sdk=35
ro.board.api_level=202504
ro.product.first_api_level=33
```

与任务书 §3.2 的三项要求逐条对照：
- 来源 = Linaro db845c android15 userdebug ✔（fingerprint 自证）
- 日期 2024-09-04 ✔（build date 自证）
- SDK 35 / VanillaIceCream，**非** Huawei SDK30 ✔

## 4. vendor_apex 准备（T1 输出契约项）

用 erofs-utils 1.7.1 `fsck.erofs --extract` 解包 vendor_a（WSL 免 root 安装，过程见 `raw/T2_HOST_TOOLCHAIN.txt`）：

- `/apex` 含 3 个 APEX：`com.android.hardware.cas.apex`、`com.android.hardware.thermal.apex`、`com.google.cf.health.apex`
- 逐个 `unzip` + `debugfs -R rdump` 解出 payload 到 `_ai6t/repro/build/T1/rb5/vendor_apex/<name>/root/`，VINTF XML 就位：
  - `com.android.hardware.cas/root/etc/vintf/android.hardware.cas-service.xml`
  - `com.android.hardware.thermal/root/etc/vintf/android.hardware.thermal.example.xml`
  - `com.google.cf.health/root/etc/vintf/android.hardware.health-service.cuttlefish.xml`
- 备案差异：三个 `apex_manifest.pb` 的可见字符串均无 `minSdkVersion`/`VanillaIceCream`。README 第 6 条的表述在本副本未见直接证据；不影响后续动作（删 cas/thermal、health 落 `/vendor/bin/hw`），仅记录。

## 5. HTTP 元数据

本轮直接采用上一轮已留痕的下载（`_ai3t/raw/C_LINARO_DL.log` 含 HEAD 响应头、Content-Length、curl 返回码、`-C -` 断点续传记录）。本轮未重复发起 HTTP 请求，无新增 headers 可录；文件级完整性以 sha256 + `gzip -t` 为准。

## 6. 对旧报告的一处更正

上一轮报告（AI5 前后）曾把 `_rb5run/dl/super.img.gz`（fanout 产物，`4a3a9c41…`）与单连接产物（`07eae627…`）混写。实际：fanout 产物从未通过 `gzip -t`；真正 PASS 的副本一直在 `D:/Downloads/`。本轮已在 `INPUTS_MANIFEST.tsv` 中把 fanout 件标注 `[QUARANTINED]`。
