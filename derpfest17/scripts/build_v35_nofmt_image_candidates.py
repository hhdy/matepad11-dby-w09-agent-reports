#!/usr/bin/env python3
"""Build host-only no-format copies of the pinned WQSQW v35 boot and ramdisk.

Original images are never modified. The boot candidate replaces only the
metadata fsmgr_flags properties in the three vendor FDTs. The ramdisk candidate
replaces only the metadata row in the original newc CPIO. No vbmeta is produced.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import struct
from pathlib import Path

BOOT_SHA = "93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb"
RAMDISK_SHA = "73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172"
FSTAB_ORIGINAL_SHA = "aaa920e038f4fa167a04eb3feb4a5bb7602cf21b24527e04f8499fb4aac196ad"
FSTAB_CANDIDATE_SHA = "257113718c34072cbdad9fb20fa82037fbc6d1f218b429c23c8c04e362b8805b"
FDT_CANDIDATE_SHA = [
    "11d399f3eaa36344e749809863149bb91dd2176db7637d9cf35ba4dfdacc30fa",
    "64321bb4c606e35ebdaae6b36c2f49ba0ac834e8e46555ad4615f0e172aceb9a",
    "757bbcf6ea55c771f31ef499474da0242cf0f806a5c8930a4b98cd27b943fbd4",
    "c09a56af62d9897e87d64b71f4fd750ace969f2f167ec82839bb8abeb96f4f57",
]
FDT_MAGIC = b"\xd0\x0d\xfe\xed"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def align(n: int, a: int) -> int:
    return (n + a - 1) // a * a


def parse_newc(blob: bytes) -> tuple[list[dict], bytes]:
    entries: list[dict] = []
    off = 0
    trailer_seen = False
    tail = b""
    while off + 110 <= len(blob):
        start = off
        hdr = blob[off:off + 110]
        if hdr[:6] != b"070701":
            raise ValueError(f"newc magic mismatch at offset {off}")
        fields = [int(hdr[6 + i * 8:14 + i * 8], 16) for i in range(13)]
        filesize, namesize = fields[6], fields[11]
        name_start = off + 110
        name_end = name_start + namesize
        if namesize < 1 or name_end > len(blob):
            raise ValueError("invalid newc namesize")
        name_raw = blob[name_start:name_end]
        if name_raw[-1:] != b"\0":
            raise ValueError("newc name missing NUL terminator")
        name = name_raw[:-1].decode("utf-8", "strict")
        data_start = align(name_end, 4)
        data_end = data_start + filesize
        entry_end = align(data_end, 4)
        if data_end > len(blob) or entry_end > len(blob):
            raise ValueError(f"newc entry out of bounds: {name}")
        entries.append({
            "name": name,
            "fields": fields,
            "header": hdr,
            "name_raw": name_raw,
            "data": blob[data_start:data_end],
            "raw": blob[start:entry_end],
        })
        off = entry_end
        if name == "TRAILER!!!":
            trailer_seen = True
            tail = blob[off:]
            break
    if not trailer_seen:
        raise ValueError("newc TRAILER!!! not found")
    return entries, tail


def build_ramdisk_candidate(original_img: bytes, candidate_fstab: bytes) -> tuple[bytes, dict]:
    if sha(original_img) != RAMDISK_SHA:
        raise ValueError("original ramdisk SHA does not match pinned WQSQW v35 sample")
    if sha(candidate_fstab) != FSTAB_CANDIDATE_SHA:
        raise ValueError("candidate fstab SHA does not match validated no-format file")
    if original_img[:8] != b"ANDROID!":
        raise ValueError("ramdisk image magic mismatch")

    kernel_size = struct.unpack_from("<I", original_img, 8)[0]
    old_ramdisk_size = struct.unpack_from("<I", original_img, 16)[0]
    page_size = struct.unpack_from("<I", original_img, 36)[0]
    header_version = struct.unpack_from("<I", original_img, 40)[0]
    if (kernel_size, old_ramdisk_size, page_size, header_version, len(original_img)) != (
        0, 1_716_799, 2048, 0, 2_097_152
    ):
        raise ValueError("ramdisk header differs from pinned v0 sample")

    old_gzip = original_img[page_size:page_size + old_ramdisk_size]
    old_cpio = gzip.decompress(old_gzip)
    entries, cpio_tail = parse_newc(old_cpio)
    original_matches = [e for e in entries if e["name"] in {
        "first_stage_ramdisk/fstab.qcom", "./first_stage_ramdisk/fstab.qcom"
    }]
    if len(original_matches) != 1:
        raise ValueError(f"expected one first-stage fstab, got {len(original_matches)}")
    target = original_matches[0]
    if sha(target["data"]) != FSTAB_ORIGINAL_SHA:
        raise ValueError("extracted original fstab SHA mismatch")
    if target["data"].count(b"check,formattable") != 1:
        raise ValueError("original fstab does not contain exactly one check,formattable metadata flag")

    pieces = []
    replacement_count = 0
    for entry in entries:
        if entry is target:
            hdr = bytearray(entry["header"])
            hdr[54:62] = f"{len(candidate_fstab):08x}".encode("ascii")
            name_raw = entry["name_raw"]
            data_start_relative = align(110 + len(name_raw), 4)
            prefix = bytes(hdr) + name_raw + b"\0" * (data_start_relative - 110 - len(name_raw))
            data_pad = b"\0" * (align(len(candidate_fstab), 4) - len(candidate_fstab))
            pieces.append(prefix + candidate_fstab + data_pad)
            replacement_count += 1
        else:
            pieces.append(entry["raw"])
    if replacement_count != 1:
        raise ValueError(f"expected one CPIO replacement, got {replacement_count}")
    pieces.append(cpio_tail)
    candidate_cpio = b"".join(pieces)

    check_entries, _ = parse_newc(candidate_cpio)
    if len(entries) != len(check_entries):
        raise ValueError("CPIO entry count changed")
    for before, after in zip(entries, check_entries):
        if before["name"] != after["name"]:
            raise ValueError("CPIO entry ordering/name changed")
        if before["name"] == target["name"]:
            if after["data"] != candidate_fstab:
                raise ValueError("rebuilt CPIO fstab payload mismatch")
            old_fields, new_fields = before["fields"][:], after["fields"][:]
            old_fields[6] = new_fields[6]
            if old_fields != new_fields:
                raise ValueError("fstab CPIO metadata fields changed beyond filesize")
        elif before["raw"] != after["raw"]:
            raise ValueError(f"non-target CPIO entry changed: {before['name']}")

    new_gzip = gzip.compress(candidate_cpio, compresslevel=9, mtime=0)
    if len(new_gzip) > len(original_img) - page_size:
        raise ValueError("rebuilt ramdisk payload exceeds original 2 MiB capacity")

    header = bytearray(original_img[:page_size])
    struct.pack_into("<I", header, 16, len(new_gzip))
    candidate_img = bytes(header) + new_gzip
    candidate_img += b"\0" * (len(original_img) - len(candidate_img))
    if len(candidate_img) != len(original_img):
        raise ValueError("candidate ramdisk output size mismatch")

    final_size = struct.unpack_from("<I", candidate_img, 16)[0]
    final_gzip = candidate_img[page_size:page_size + final_size]
    final_cpio = gzip.decompress(final_gzip)
    final_entries, _ = parse_newc(final_cpio)
    if len(final_entries) != len(entries):
        raise ValueError("final CPIO entry count changed")
    for before, after in zip(entries, final_entries):
        if before["name"] != after["name"]:
            raise ValueError("final CPIO entry ordering changed")
        if before["name"] == target["name"]:
            if sha(after["data"]) != FSTAB_CANDIDATE_SHA:
                raise ValueError("final fstab SHA mismatch")
        elif before["raw"] != after["raw"]:
            raise ValueError(f"final non-target CPIO entry changed: {before['name']}")

    if candidate_img[:16] != original_img[:16] or candidate_img[20:page_size] != original_img[20:page_size]:
        raise ValueError("ramdisk header changed outside ramdisk_size field")
    init_before = [e for e in entries if e["name"] == "init"]
    init_after = [e for e in final_entries if e["name"] == "init"]
    init_unchanged = len(init_before) == len(init_after) == 1 and sha(init_before[0]["data"]) == sha(init_after[0]["data"])
    if not init_unchanged:
        raise ValueError("init payload changed unexpectedly")

    return candidate_img, {
        "original_sha256": sha(original_img),
        "candidate_sha256": sha(candidate_img),
        "image_bytes": len(candidate_img),
        "header_version": header_version,
        "page_size": page_size,
        "original_ramdisk_size": old_ramdisk_size,
        "candidate_ramdisk_size": len(new_gzip),
        "original_gzip_sha256": sha(old_gzip),
        "candidate_gzip_sha256": sha(new_gzip),
        "original_cpio_bytes": len(old_cpio),
        "candidate_cpio_bytes": len(candidate_cpio),
        "original_fstab_sha256": sha(target["data"]),
        "candidate_fstab_sha256": sha(candidate_fstab),
        "cpio_entry_count": len(entries),
        "non_target_cpio_entries_byte_identical": True,
        "init_sha256_unchanged": True,
        "api_ident_note": "The /init payload is unchanged; prior audit identifies its note as API 36, not API 37."
    }


def build_boot_candidate(original_img: bytes, out_dir: Path) -> tuple[bytes, dict]:
    if sha(original_img) != BOOT_SHA:
        raise ValueError("original boot SHA does not match pinned WQSQW v35 sample")
    if len(original_img) != 100_663_296 or original_img[:8] != b"ANDROID!":
        raise ValueError("boot image size/magic mismatch")
    kernel_size = struct.unpack_from("<I", original_img, 8)[0]
    ramdisk_size = struct.unpack_from("<I", original_img, 16)[0]
    second_size = struct.unpack_from("<I", original_img, 24)[0]
    page_size = struct.unpack_from("<I", original_img, 36)[0]
    header_version = struct.unpack_from("<I", original_img, 40)[0]
    recovery_dtbo_size = struct.unpack_from("<I", original_img, 1632)[0]
    old_dtb_size = struct.unpack_from("<I", original_img, 1648)[0]
    dtb_off = align(page_size + kernel_size + ramdisk_size + second_size + recovery_dtbo_size, page_size)
    if (kernel_size, ramdisk_size, second_size, page_size, header_version, old_dtb_size, dtb_off) != (
        14_608_889, 0, 0, 4096, 2, 1_664_243, 14_614_528
    ):
        raise ValueError("boot header differs from pinned WQSQW v35 image")

    candidate_blobs = []
    for i in range(4):
        blob = (out_dir / f"candidate_fdt_{i:02d}.dtb").read_bytes()
        if sha(blob) != FDT_CANDIDATE_SHA[i] or blob[:4] != FDT_MAGIC:
            raise ValueError(f"candidate FDT{i} identity/magic mismatch")
        if struct.unpack_from(">I", blob, 4)[0] != len(blob):
            raise ValueError(f"candidate FDT{i} totalsize mismatch")
        candidate_blobs.append(blob)
    pool = b"".join(candidate_blobs)
    old_end = dtb_off + old_dtb_size
    if old_end > len(original_img):
        raise ValueError("original DTB pool extends beyond boot image")
    if any(original_img[old_end:]):
        raise ValueError("non-zero data exists after original FDT pool; refusing to alter it")

    kernel_blob = original_img[page_size:page_size + kernel_size]
    # AOSP mkbootimg update_sha() hashes each section followed by its 32-bit
    # byte length. For v2, the ID includes kernel, ramdisk, second, recovery_dtbo,
    # and DTB. Verify the original ID before generating a new canonical ID.
    def boot_image_id(dtb_blob: bytes) -> bytes:
        digest = hashlib.sha1()
        sections = (kernel_blob, b"", b"", b"", dtb_blob)
        for section in sections:
            digest.update(section)
            digest.update(struct.pack("<I", len(section)))
        return digest.digest().ljust(32, b"\0")
    original_pool = original_img[dtb_off:dtb_off + old_dtb_size]
    original_id = original_img[576:608]
    expected_original_id = boot_image_id(original_pool)
    original_id_matches_aosp_formula = (original_id == expected_original_id)
    # The source v35 image has a non-canonical/stale ID. Keep source untouched,
    # but recompute the candidate ID from exact sections per AOSP mkbootimg.

    candidate = bytearray(original_img)
    struct.pack_into("<I", candidate, 1648, len(pool))
    candidate_id = boot_image_id(pool)
    candidate[576:608] = candidate_id
    candidate[dtb_off:dtb_off + len(pool)] = pool
    candidate[dtb_off + len(pool):] = b"\0" * (len(candidate) - dtb_off - len(pool))
    if len(candidate) != len(original_img):
        raise ValueError("candidate boot output size mismatch")
    if candidate[:576] != original_img[:576]:
        raise ValueError("boot bytes before header id changed")
    if candidate[608:1648] != original_img[608:1648]:
        raise ValueError("boot bytes after id and before dtb_size changed")
    if candidate[1652:dtb_off] != original_img[1652:dtb_off]:
        raise ValueError("boot bytes between dtb_size and FDT pool changed")
    if sha(candidate[page_size:page_size + kernel_size]) != sha(original_img[page_size:page_size + kernel_size]):
        raise ValueError("kernel/shim payload changed")

    candidate_pool = bytes(candidate[dtb_off:dtb_off + len(pool)])
    parsed, off = [], 0
    while off < len(candidate_pool):
        if candidate_pool[off:off+4] != FDT_MAGIC:
            raise ValueError("candidate boot FDT pool framing invalid")
        total = struct.unpack_from(">I", candidate_pool, off+4)[0]
        if total < 40 or off + total > len(candidate_pool):
            raise ValueError("candidate boot FDT entry out of range")
        parsed.append(candidate_pool[off:off+total])
        off += total
    if len(parsed) != 4 or off != len(pool):
        raise ValueError("candidate boot FDT count mismatch")
    if parsed != candidate_blobs:
        raise ValueError("candidate boot FDT pool differs from approved FDT candidates")
    candidate_id_verified = (candidate[576:608] == boot_image_id(candidate_pool))
    if not candidate_id_verified:
        raise ValueError("candidate boot header ID does not match AOSP mkbootimg section-hash formula")

    return bytes(candidate), {
        "original_sha256": sha(original_img),
        "candidate_sha256": sha(candidate),
        "image_bytes": len(candidate),
        "header_version": header_version,
        "original_header_id_sha1": original_id.hex(),
        "candidate_header_id_sha1": candidate[576:608].hex(),
        "original_header_id_matches_aosp_formula": original_id_matches_aosp_formula,
        "original_header_id_recomputed_sha1": expected_original_id.hex(),
        "candidate_header_id_matches_aosp_formula": candidate_id_verified,
        "page_size": page_size,
        "kernel_size": kernel_size,
        "kernel_shim_sha256_unchanged": sha(candidate[page_size:page_size+kernel_size]),
        "original_dtb_pool_offset": dtb_off,
        "original_dtb_pool_bytes": old_dtb_size,
        "candidate_dtb_pool_bytes": len(pool),
        "dtb_size_delta": len(pool) - old_dtb_size,
        "fdt_count": len(parsed),
        "fdt_candidate_sha256": [sha(x) for x in parsed],
        "all_non_target_boot_bytes_unchanged": True,
    }


def build_noearlycon_candidate(boot_img: bytes) -> tuple[bytes, dict]:
    """Create a one-token diagnostic variant from the verified no-format boot candidate."""
    EXPECTED_BASE_SHA = "7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070"
    token = b"earlycon=msm_geni_serial,0xa90000"
    if sha(boot_img) != EXPECTED_BASE_SHA:
        raise ValueError("no-earlycon variant must start from the current frozen no-format boot candidate")
    if len(boot_img) != 100_663_296 or boot_img[:8] != b"ANDROID!":
        raise ValueError("no-earlycon source boot identity/size mismatch")

    cmd_raw = boot_img[64:576]
    cmd = cmd_raw.split(b"\0", 1)[0]
    if cmd.count(token) != 1:
        raise ValueError(f"expected exactly one {token.decode()} token in boot cmdline")

    start = cmd.index(token)
    end = start + len(token)
    if start > 0 and cmd[start - 1:start] == b" ":
        start -= 1
    elif end < len(cmd) and cmd[end:end + 1] == b" ":
        end += 1
    new_cmd = cmd[:start] + cmd[end:]
    new_cmd_field = new_cmd + b"\0" * (512 - len(new_cmd))
    if len(new_cmd_field) != 512:
        raise ValueError("updated cmdline does not fit boot v2 header field")

    candidate = bytearray(boot_img)
    candidate[64:576] = new_cmd_field
    if candidate[:64] != boot_img[:64] or candidate[576:] != boot_img[576:]:
        raise ValueError("no-earlycon variant changed bytes outside cmdline field")
    new_decoded = bytes(candidate[64:576]).split(b"\0", 1)[0]
    if token in new_decoded:
        raise ValueError("earlycon token remains in candidate cmdline")
    old_tokens = cmd.decode("ascii", "strict").split()
    new_tokens = new_decoded.decode("ascii", "strict").split()
    expected_tokens = old_tokens[:]
    expected_tokens.remove(token.decode())
    if new_tokens != expected_tokens:
        raise ValueError("cmdline token sequence changed beyond removal of earlycon")

    page = struct.unpack_from("<I", candidate, 36)[0]
    kernel_size = struct.unpack_from("<I", candidate, 8)[0]
    dtb_size = struct.unpack_from("<I", candidate, 1648)[0]
    dtb_off = align(page + kernel_size, page)
    boot_id = bytes(candidate[576:608])
    return bytes(candidate), {
        "base_candidate_sha256": sha(boot_img),
        "candidate_sha256": sha(candidate),
        "image_bytes": len(candidate),
        "removed_token": token.decode(),
        "cmdline_before": cmd.decode("ascii"),
        "cmdline_after": new_decoded.decode("ascii"),
        "header_id_unchanged": boot_id == bytes(boot_img[576:608]),
        "header_id_sha1": boot_id.hex(),
        "kernel_shim_sha256_unchanged": sha(candidate[page:page + kernel_size]),
        "dtb_pool_sha256_unchanged": sha(candidate[dtb_off:dtb_off + dtb_size]),
        "all_bytes_outside_cmdline_unchanged": candidate[:64] == boot_img[:64] and candidate[576:] == boot_img[576:],
        "pstore_ramoops_verified": False,
        "device_tested": False,
        "status": "HOST_DIAGNOSTIC_ONLY_PSTORE_AND_RUNTIME_VALIDATION_PENDING",
    }


def build_corrected_earlycon_candidate(boot_img: bytes) -> tuple[bytes, dict]:
    """Replace only the mismatched earlycon handler name using the audited GENI driver name."""
    EXPECTED_BASE_SHA = "7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070"
    old_token = b"earlycon=msm_geni_serial,0xa90000"
    new_token = b"earlycon=qcom_geni,0xa90000"
    if sha(boot_img) != EXPECTED_BASE_SHA:
        raise ValueError("corrected-earlycon variant must start from the current frozen no-format boot candidate")
    if len(boot_img) != 100_663_296 or boot_img[:8] != b"ANDROID!":
        raise ValueError("corrected-earlycon source boot identity/size mismatch")

    cmd = boot_img[64:576].split(b"\0", 1)[0]
    if cmd.count(old_token) != 1 or new_token in cmd:
        raise ValueError("expected exactly one old earlycon token and no corrected token")
    new_cmd = cmd.replace(old_token, new_token, 1)
    if len(new_cmd) >= 512:
        raise ValueError("corrected cmdline does not fit the primary boot v2 cmdline field")
    new_field = new_cmd + b"\0" * (512 - len(new_cmd))

    candidate = bytearray(boot_img)
    candidate[64:576] = new_field
    if candidate[:64] != boot_img[:64] or candidate[576:] != boot_img[576:]:
        raise ValueError("corrected-earlycon variant changed bytes outside cmdline field")
    decoded = bytes(candidate[64:576]).split(b"\0", 1)[0]
    old_tokens = cmd.decode("ascii", "strict").split()
    new_tokens = decoded.decode("ascii", "strict").split()
    expected = old_tokens[:]
    expected[expected.index(old_token.decode())] = new_token.decode()
    if new_tokens != expected:
        raise ValueError("cmdline changed beyond one earlycon handler-name substitution")

    page = struct.unpack_from("<I", candidate, 36)[0]
    kernel_size = struct.unpack_from("<I", candidate, 8)[0]
    dtb_size = struct.unpack_from("<I", candidate, 1648)[0]
    dtb_off = align(page + kernel_size, page)
    boot_id = bytes(candidate[576:608])
    return bytes(candidate), {
        "base_candidate_sha256": sha(boot_img),
        "candidate_sha256": sha(candidate),
        "image_bytes": len(candidate),
        "old_token": old_token.decode(),
        "new_token": new_token.decode(),
        "cmdline_before": cmd.decode("ascii"),
        "cmdline_after": decoded.decode("ascii"),
        "header_id_unchanged": boot_id == bytes(boot_img[576:608]),
        "header_id_sha1": boot_id.hex(),
        "kernel_shim_sha256_unchanged": sha(candidate[page:page + kernel_size]),
        "dtb_pool_sha256_unchanged": sha(candidate[dtb_off:dtb_off + dtb_size]),
        "all_bytes_outside_cmdline_unchanged": candidate[:64] == boot_img[:64] and candidate[576:] == boot_img[576:],
        "driver_registration_evidence": "Pinned android17-6.18 qcom_geni_serial.c declares OF_EARLYCON_DECLARE(qcom_geni, qcom,geni-debug-uart); source report says msm_geni_serial is not declared there.",
        "fdt_uart_evidence": "Inner mainline FDT serial@a90000 is compatible qcom,geni-debug-uart, status okay; stdout-path serial0:115200n8.",
        "device_tested": False,
        "status": "HOST_DIAGNOSTIC_ONLY_NOT_DEVICE_TESTED",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=Path, required=True)
    ap.add_argument("--ramdisk", type=Path, required=True)
    ap.add_argument("--outdir", type=Path, required=True)
    args = ap.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)
    boot = args.boot.read_bytes()
    ramdisk = args.ramdisk.read_bytes()
    candidate_fstab = (args.outdir / "ramdisk_fstab_candidate.noformat.qcom").read_bytes()

    boot_candidate, boot_report = build_boot_candidate(boot, args.outdir)
    ramdisk_candidate, ramdisk_report = build_ramdisk_candidate(ramdisk, candidate_fstab)
    noearlycon_candidate, noearlycon_report = build_noearlycon_candidate(boot_candidate)
    corrected_earlycon_candidate, corrected_earlycon_report = build_corrected_earlycon_candidate(boot_candidate)

    (args.outdir / "boot_v35_nofmt_candidate.img").write_bytes(boot_candidate)
    (args.outdir / "boot_v35_nofmt_noearlycon_candidate.img").write_bytes(noearlycon_candidate)
    (args.outdir / "boot_v35_nofmt_qcom_geni_earlycon_candidate.img").write_bytes(corrected_earlycon_candidate)
    (args.outdir / "ramdisk_v35_nofmt_candidate.img").write_bytes(ramdisk_candidate)
    (args.outdir / "EARLYCON_DIAGNOSTIC_REPORT.json").write_text(
        json.dumps(noearlycon_report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (args.outdir / "CORRECTED_EARLYCON_DIAGNOSTIC_REPORT.json").write_text(
        json.dumps(corrected_earlycon_report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    earlycon_md = [
        "# WQSQW v35 no-earlycon diagnostic candidate",
        "",
        "Status: HOST_DIAGNOSTIC_ONLY_PSTORE_AND_RUNTIME_VALIDATION_PENDING",
        "",
        f"- Base no-format boot SHA-256: {noearlycon_report['base_candidate_sha256']}",
        f"- Variant SHA-256: {noearlycon_report['candidate_sha256']}",
        f"- Size: {noearlycon_report['image_bytes']} bytes (96 MiB)",
        f"- Removed exactly one cmdline token: {noearlycon_report['removed_token']}",
        f"- Header ID preserved: {noearlycon_report['header_id_unchanged']} ({noearlycon_report['header_id_sha1']})",
        f"- Kernel/shim SHA-256 unchanged: {noearlycon_report['kernel_shim_sha256_unchanged']}",
        f"- DTB pool SHA-256 unchanged: {noearlycon_report['dtb_pool_sha256_unchanged']}",
        f"- All bytes outside cmdline field unchanged: {noearlycon_report['all_bytes_outside_cmdline_unchanged']}",
        "- This is a diagnostic-only host candidate, not a recommendation to flash.",
        "- Before any device test, prove CONFIG_PSTORE_RAM/CONFIG_RAMOOPS and the final post-shim ramoops FDT handoff, or provide another reliable log capture path.",
        "- No device test has been performed; no user flashing approval exists."
    ]
    (args.outdir / "EARLYCON_DIAGNOSTIC_REPORT.md").write_text("\n".join(earlycon_md) + "\n", encoding="utf-8")
    corrected_md = [
        "# WQSQW v35 corrected qcom_geni earlycon diagnostic candidate",
        "",
        "Status: HOST_DIAGNOSTIC_ONLY_NOT_DEVICE_TESTED",
        "",
        f"- Base no-format boot SHA-256: {corrected_earlycon_report['base_candidate_sha256']}",
        f"- Variant SHA-256: {corrected_earlycon_report['candidate_sha256']}",
        f"- Size: {corrected_earlycon_report['image_bytes']} bytes (96 MiB)",
        f"- Replaced exactly one token: {corrected_earlycon_report['old_token']} -> {corrected_earlycon_report['new_token']}",
        f"- Header ID preserved: {corrected_earlycon_report['header_id_unchanged']} ({corrected_earlycon_report['header_id_sha1']})",
        f"- Kernel/shim SHA-256 unchanged: {corrected_earlycon_report['kernel_shim_sha256_unchanged']}",
        f"- DTB pool SHA-256 unchanged: {corrected_earlycon_report['dtb_pool_sha256_unchanged']}",
        f"- All bytes outside cmdline field unchanged: {corrected_earlycon_report['all_bytes_outside_cmdline_unchanged']}",
        "- Rationale: pinned qcom_geni_serial.c declares qcom_geni for qcom,geni-debug-uart; old handler string msm_geni_serial is not declared in this driver.",
        "- Inner mainline FDT serial@a90000 is qcom,geni-debug-uart and stdout-path serial0:115200n8.",
        "- This is a host-only diagnostic candidate. No physical-device test has been performed."
    ]
    (args.outdir / "CORRECTED_EARLYCON_DIAGNOSTIC_REPORT.md").write_text("\n".join(corrected_md) + "\n", encoding="utf-8")

    report = {
        "status": "HOST_CANDIDATES_READY_NOT_FLASH_READY",
        "boot": boot_report,
        "ramdisk": ramdisk_report,
        "not_ready_reasons": [
            "Original v35 boot header ID is non-canonical against AOSP mkbootimg formula; candidate ID was recomputed and verified.",
            "No vbmeta candidate or device-verified AVB path.",
            "Target device was not connected for partition-size, current-slot, vbmeta.device_state or backup checks.",
            "Runtime-selected VD board-id 0x200e base FDT/DTBO remains unverified.",
            "The unchanged /init payload is API 36 per prior audit, not certified API 37.",
            "No image has been flashed and no final release manifest/user authorization exists."
        ]
    }
    (args.outdir / "NOFORMAT_IMAGE_BUILD_REPORT.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    md = [
        "# WQSQW v35 no-format boot and ramdisk host candidates",
        "",
        "Status: HOST_CANDIDATES_READY_NOT_FLASH_READY",
        "",
        "## Boot candidate",
        f"- Original SHA-256: {boot_report['original_sha256']}",
        f"- Candidate SHA-256: {boot_report['candidate_sha256']}",
        f"- Image size: {boot_report['image_bytes']} bytes (unchanged 96 MiB)",
        f"- DTB pool: {boot_report['original_dtb_pool_bytes']} -> {boot_report['candidate_dtb_pool_bytes']} bytes",
        f"- Kernel/shim SHA-256 remains: {boot_report['kernel_shim_sha256_unchanged']}",
        "- Only header id (recomputed using AOSP mkbootimg SHA-1 section+size formula), header dtb_size, and the DTB pool were changed; kernel/shim and all other header fields were preserved.",
        "",
        "## Ramdisk candidate",
        f"- Original SHA-256: {ramdisk_report['original_sha256']}",
        f"- Candidate SHA-256: {ramdisk_report['candidate_sha256']}",
        f"- Image size: {ramdisk_report['image_bytes']} bytes (unchanged 2 MiB)",
        f"- Ramdisk payload size: {ramdisk_report['original_ramdisk_size']} -> {ramdisk_report['candidate_ramdisk_size']} bytes",
        f"- Original fstab SHA-256: {ramdisk_report['original_fstab_sha256']}",
        f"- Candidate fstab SHA-256: {ramdisk_report['candidate_fstab_sha256']}",
        "- Only the metadata CPIO entry content and its newc filesize field changed; every other CPIO entry remains byte-identical.",
        f"- init SHA-256 unchanged: {ramdisk_report['init_sha256_unchanged']}; {ramdisk_report['api_ident_note']}",
        "",
        "## Not ready",
        "",
        *[f"- {x}" for x in report["not_ready_reasons"]],
        "",
        "These are host-side candidates only, not a flash package or permission to write the device."
    ]
    (args.outdir / "NOFORMAT_IMAGE_BUILD_REPORT.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
