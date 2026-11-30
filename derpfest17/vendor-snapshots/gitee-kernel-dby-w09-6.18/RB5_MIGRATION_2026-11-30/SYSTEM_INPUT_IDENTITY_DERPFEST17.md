# System input identity -- DerpFest 17

```
DERPFEST_SYSTEM_NOT_BUILT
```

No DerpFest 17 `system.img` exists on this host, and none is referenced by the
pinned repository. Gate P1 for DerpFest is therefore `NOT AVAILABLE`, and P8
(`DERPFEST17_SYSTEM_COMPATIBILITY_MATRIX.md`) is not executed: the taskbook
forbids creating a stand-in image, and no AOSP result may be copied to stand in
for a DerpFest result.

## What was searched

| Location | Result |
|---|---|
| task workspace `D:\workbuddy\2026-11-23-22-29-12` (maxdepth 3, name `*derpfest*`) | two report directories only: `github_upload/derpfest17/`, `github_upload/kernel-baseline/derpfest/` |
| `github_upload/kernel-baseline/derpfest/` | a single document, `dby-w09-derpfest-port-path-assessment.md`; no images |
| any `system.img` in the workspace (maxdepth 4) | none |
| any image 2.8-3.2 GB in the workspace (maxdepth 3) | none other than the control super in `%HOST%/Downloads` |
| pinned Gitee tree | ships `gitee-assets/{vendor,odm,cust}.img.gz` only; `gitee-assets/README.md` states system is the stock GSI and was deliberately not uploaded |

## What would unblock it

1. A built DerpFest 17 `system.img` (or the full `super` it lives in), plus the
   manifest branch/commit and `build_fingerprint` used to produce it.
2. Then P8 step 1-2: extract `system/system_ext/product/APEX/VINTF/FCM/VNDK`
   and read the same property set as the AOSP control
   (`SYSTEM_INPUT_IDENTITY_AOSP_CONTROL.md`), so the two can be diffed on
   identical fields.
3. Then P8 step 4 uses DerpFest's own `checkvintf` and `secilc`, not the AOSP
   ones, which is another reason the AOSP results cannot be reused.

Until 1 exists, `DERPFEST17_RB5_VENDOR_CHECKVINTF.txt`,
`DERPFEST17_RB5_LINKER_APEX_AUDIT.md` and `DERPFEST17_SUPER_CANDIDATE.sha256`
are intentionally absent rather than filled with AOSP-derived content.
