# R14 DBY-W09 VD rootparam overlay compile audit

- Source: dts/dby-w09-ack18-rootparam-vd.dtso.candidate
- R14 kernel common commit: 26c72498ee16574e937fb78bfbbdd2c4ddf3e806
- R14 source tree: d50844ca0c3ef306d8569b6524df2f8fde7607ce
- DTC: Version: DTC 1.7.2-g52f07dcc
- Overlay source SHA-256: b8e31ac84742d203777093d93ba363770ca4a0f99e572dff56141f7487ddfd47
- Compiled raw DTBO SHA-256: 7927de2d2602f9110a896c8f13d374c33f5ddec5b4eee4c4218f8683c1a2f6f6
- Compiled raw DTBO size: 536 bytes
- DTC -@ compile: PASS
- __fixups__/rootparam: PASS
- Five Entry2 identity payload properties: PASS

## Acceptance boundary

- This is a raw overlay-component compile only. The binary DTBO is deleted after hashing and is not uploaded or committed.
- The eventual base board DTB must be compiled with -@ to export the rootparam symbol.
- No fdtoverlay composite was attempted because the final stock HOS4.3 base FDT, complete 37-child reserved-memory handoff, and PMIC input-parent contract remain unresolved.
- No dtbo.img table id/rev was assigned; no packaging, flashing or device access occurred.

## Decompiled overlay (source-derived)


