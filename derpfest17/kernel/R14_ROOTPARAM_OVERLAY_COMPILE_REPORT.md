# R14 DBY-W09 VD base/overlay composite compile audit

- R14 kernel common commit: 26c72498ee16574e937fb78bfbbdd2c4ddf3e806
- R14 source tree: d50844ca0c3ef306d8569b6524df2f8fde7607ce
- DTC: Version: DTC 1.7.2-g52f07dcc
- Base DTS source SHA-256: 1026e8617c12893ef52ba2780a78290d9d2ae2a88198e190720a265600a56d29
- Overlay DTS source SHA-256: b8e31ac84742d203777093d93ba363770ca4a0f99e572dff56141f7487ddfd47
- Base candidate DTB SHA-256: 72227dd56995ab52d1a15be81021c19c697f936eb06729fe639bed76799085b6
- Raw overlay DTBO SHA-256: 7927de2d2602f9110a896c8f13d374c33f5ddec5b4eee4c4218f8683c1a2f6f6
- Composite DTB SHA-256: d3939720720650643b6bade56f19451e236fc078a0270be164768707ba9bdec2
- DTC -@ base symbol export: PASS
- Overlay __fixups__/rootparam: PASS
- fdtoverlay composite fixup resolution: PASS
- Six board/Entry2 identity properties: PASS
- Base memory node: present (not yet reconciled with final HOS4.3 ABL handoff)
- Base reserved-memory node: present (not yet reconciled with final HOS4.3 37-child census)

## Acceptance boundary

- This is a disposable syntax/fixup composite against the current incomplete R14 board DTS candidate. It is not a bootable or production DTB.
- The base candidate still lacks the verified final 12,185 MiB ABL memory handoff and complete stock reserved-memory children; PM8150 physical input-parent evidence is unresolved.
- The stock Entry2 USB3 PHY extcon and qmp-phy-init-seq raw payloads are unavailable and are not invented here.
- Compiled base, overlay and composite binaries are deleted after hashing; none are uploaded or committed.
- No dtbo.img table metadata was generated, no firmware was packaged, and no device was flashed.

## Composite rootparam subtree

```dts
	rootparam {
		huawei,modem_id = <0xffffffff 0x00>;
		hardware_version = "SH1DBSLM";
		qcom,product_name = "DBY-W09";
		qcom,board_name = "DBY_W09_VD";
		qcom,boardid = <0x08 0x02 0x00 0x06>;
		phandle = <0x201>;
	};
```
