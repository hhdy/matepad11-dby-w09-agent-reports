# GSI_INPUT_REPORT（AI1 精确复现轮 · 2026-12-01）

任务书：`NEXT_EXECUTION_RECOVER_FASTBOOT_AND_FINISH_BUILD_2026-12-01.zh-CN.md` §2
状态：**PASS**

## 1. 获取原版 GSI（CP2A.260605.012）

- 来源：Android 17 GSI binaries release notes（developer.android.com/about/versions/17/gsi-release-notes，经本机代理抓取存档 `raw/GSI_PAGE.html`）。
- 选择变体：`aosp_arm64-exp-CP2A.260605.012-15430684-8e545e1e.zip`（纯 AOSP，符合 README「原版 AOSP GSI，user 版，未修改」）。
- 下载：dl.google.com/developers/android/cinnamonbun/images/gsi/...，直连 10 MB/s。
- 官方 SHA-256（页面原文）：`8e545e1e1e977c3b43b4e54a3af463f3e7d1c3177b120e772138334e15f48f75`
- 实测 SHA-256：**逐字节一致**（`raw/GSI_ZIP_VERIFY.txt`）。

## 2. system 镜像身份

- `system.img`：1,904,779,264 B，**原生 raw ext4**（zip 内无 sparse 包装）。
- SHA-256：`c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e`
- 与 Gitee README 期望值（上一轮 `P1_SYSTEM_IDENTITY.txt` 记录的完整值）：**完全一致** → 任务书 §2.3 通过，无任何"同为 Android 17 就接受"的妥协。
- `vbmeta.img`：4,096 B，`b3281c527ecf2a6a743b37f5b9e118f492d2038e0a82e6777d292d1c5b42601a`（存档备查，本轮不使用）。

## 3. build_t2.sh 所需输入生成

| 输入 | 状态 | 说明 |
|---|---|---|
| `build/T1/gsi/system.img` | ✅ | 同上；与 `local/baseline/system.img` cmp 断言由 build_t2.sh 执行 |
| `system/system/` 树 | ✅ | debugfs rdump 全量解出（3,598 文件），布局 `/system`、`/system_ext`、`/product`、`/apex`；置于 `~/aosp-kernel/t2root/build/T1/gsi/system/system`（**必须放 WSL ext4**：NTFS 大小写不敏感与 `Arcturus.ogg/arcturus.ogg` 冲突实测失败） |
| `fcm_requirements.txt` | ✅ | 由 `compatibility_matrix.7.xml` + `compatibility_matrix.202604.xml` 生成，含 t2_vintf.py 断言所需两条字符串（FCM 可见最低级别=7；kernel version=6.18.0 level=202604 … configs=0）。202604 kernel 行实测：version=6.18.0、level=202604、configs=0 |
| `gsi/vndk/com.android.runtime/payload.img` | ✅ | 从 `/apex/com.android.runtime.apex` 解出，12,640,256 B |

## 4. 系统身份佐证

- GSI `build.prop`：CP2A.260605.012（`raw/GSI_BUILD_PROP.txt`）。
- SDK 37 / user 版：与旧审计（`P1_SYSTEM_IDENTITY.txt`：SDK 37、user/release-keys）一致。

## 5. 结论

T1 §3.1 阻断解除。GSI 输入链完整、字节级可验，可直接进入 T2 前置检查。
