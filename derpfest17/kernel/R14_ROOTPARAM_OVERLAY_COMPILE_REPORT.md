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
- Five rootparam Entry2 identity payload properties: PASS
- Root-level `qcom,board-id = <0x200e 0x00>` is present in the decompiled overlay; automated check for this property is added to the follow-up pass.

## Acceptance boundary

- This is a raw overlay-component compile only. The binary DTBO is deleted after hashing and is not uploaded or committed.
- The eventual base board DTB must be compiled with -@ to export the rootparam symbol.
- No fdtoverlay composite was attempted because the final stock HOS4.3 base FDT, complete 37-child reserved-memory handoff, and PMIC input-parent contract remain unresolved.
- No dtbo.img table id/rev was assigned; no packaging, flashing or device access occurred.

## Decompiled overlay (source-derived)

```dts
/dts-v1/;

/ {
	model = "Huawei MatePad 11 (2021) DBY-W09 VD";
	compatible = "huawei,dby-w09", "qcom,sm8250";
	qcom,board-id = <0x200e 0x00>;

	fragment@0 {
		target = <0xffffffff>;

		__overlay__ {
			qcom,boardid = <0x08 0x02 0x00 0x06>;
			qcom,board_name = "DBY_W09_VD";
			qcom,product_name = "DBY-W09";
			hardware_version = "SH1DBSLM";
			huawei,modem_id = <0xffffffff 0x00>;
		};
	};

	__fixups__ {
		rootparam = "/fragment@0:target:0";
	};
};
```



## Follow-up composite attempt

- Run `46256422826` attempted to compile the VD base board DTS and compose this overlay.
- The overlay source itself had already passed DTC `-@` and `__fixups__/rootparam` validation in run `46256137198`.
- The composite attempt failed at the base DTS before any DTB was produced: the workflow passed a source file containing C preprocessor `#include` directives directly to DTC, which reported a syntax error at line 22. This is a workflow preprocessing defect; it is not evidence of a valid or invalid board tree.
- The workflow now runs the kernel-style C preprocessor (`cpp -nostdinc -undef -D__DTS__ -x assembler-with-cpp`) with the exact R14 DTS include paths before invoking DTC. A new run is required.
- Until that run succeeds, base DTS syntax, base `__symbols__`, and the fdtoverlay composite remain **NOT VERIFIED**.
- Even a successful disposable composite would only validate source syntax and symbol/fixup wiring. Final HOS4.3 memory/reserved-memory handoff, PM8150 physical input parents, and USB1 DTBO payloads remain unresolved; no production DTB/DTBO is accepted.
