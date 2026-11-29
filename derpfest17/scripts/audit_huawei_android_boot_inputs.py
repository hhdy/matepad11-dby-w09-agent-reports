#!/usr/bin/env python3
"""Read-only inventory of extracted DBY-W09 Android partitions for Android 17 boot.

Input is an already-extracted directory tree containing any of:
  <root>/system, <root>/vendor, <root>/odm, <root>/cust, <root>/hw_product

The script never mounts or modifies images and never copies proprietary binaries.
It reads text metadata (build.prop, VINTF XML, init rc and linker config), then
emits a local JSON/Markdown inventory. Do not publish its output unredacted.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from typing import Any

PARTITIONS = ("system", "vendor", "odm", "cust", "hw_product")
PROPERTY_KEYS = (
    "ro.build.version.release", "ro.build.version.sdk",
    "ro.system.build.version.release", "ro.system.build.version.sdk",
    "ro.vendor.build.version.release", "ro.vendor.build.version.sdk",
    "ro.product.first_api_level", "ro.vendor.api_level", "ro.vndk.version",
    "ro.board.platform", "ro.boot.dynamic_partitions", "ro.build.type",
)
SERVICE_CATEGORIES = {
    "graphics_display": re.compile(r"composer|allocator|mapper|display|surfaceflinger|graphics", re.I),
    "audio": re.compile(r"audio|sound|pal|agm", re.I),
    "camera": re.compile(r"camera|camx|mm-qcamera", re.I),
    "wireless": re.compile(r"wifi|wlan|bluetooth|bt_|wpa|hostapd", re.I),
    "sensors": re.compile(r"sensor|ssc|sns", re.I),
    "power_health": re.compile(r"power|health|thermal|battery|charger", re.I),
    "security": re.compile(r"keymaster|gatekeeper|keystore|secure|widevine|drm", re.I),
    "location": re.compile(r"gnss|gps|location", re.I),
    "usb": re.compile(r"usb|adbd|configfs", re.I),
}
CORE_SERVICE_NAMES = {
    "servicemanager", "hwservicemanager", "vndservicemanager", "zygote",
    "zygote_secondary", "surfaceflinger", "logd", "lmkd",
}

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def locate_partition(root: Path, name: str) -> Path | None:
    direct = root / name
    if direct.is_dir():
        return direct
    if root.name == name and ((root / "etc").is_dir() or (root / "build.prop").is_file()):
        return root
    return None

def parse_properties(partition_root: Path) -> tuple[dict[str, str], list[dict[str, Any]]]:
    values: dict[str, str] = {}
    sources: list[dict[str, Any]] = []
    for path in sorted(set(partition_root.rglob("build.prop"))):
        rel = str(path.relative_to(partition_root))
        try:
            raw = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        local: dict[str, str] = {}
        for line in raw.splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            if key in PROPERTY_KEYS:
                local[key] = value.strip()
        if local:
            sources.append({"path": rel, "sha256": sha256(path), "properties": local})
            for key, value in local.items():
                values.setdefault(key, value)
    return values, sources

def text_of(node: ET.Element | None) -> str | None:
    if node is None or node.text is None:
        return None
    value = node.text.strip()
    return value or None

def parse_vintf_file(path: Path, partition: str, partition_root: Path) -> dict[str, Any]:
    rel = str(path.relative_to(partition_root))
    record: dict[str, Any] = {
        "partition": partition, "path": rel, "size": path.stat().st_size,
        "sha256": sha256(path), "parse": "ok",
    }
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        record.update({"parse": "error", "error": str(exc)})
        return record
    tag = root.tag.rsplit("}", 1)[-1]
    record["root"] = tag
    record["schema_version"] = root.attrib.get("version")
    record["type"] = root.attrib.get("type")
    target_level = root.attrib.get("target-level") or root.attrib.get("target_level")
    if target_level is None:
        target_level = text_of(root.find("target-level"))
    if target_level is not None:
        record["target_level"] = target_level
    if "level" in root.attrib:
        record["fcm_level"] = root.attrib["level"]
    hals: list[dict[str, Any]] = []
    for hal in root.findall(".//hal"):
        name = text_of(hal.find("name"))
        version_text = text_of(hal.find("version")) or ""
        versions = [x.strip() for x in version_text.split(",") if x.strip()]
        fqnames = [x.strip() for x in (hal.findtext("fqname") or "").splitlines() if x.strip()]
        interfaces = []
        for interface in hal.findall("interface"):
            interfaces.append({
                "name": text_of(interface.find("name")),
                "instances": [x.strip() for x in (interface.findtext("instance") or "").splitlines() if x.strip()],
            })
        hals.append({
            "format": hal.attrib.get("format", "hidl/default"),
            "name": name, "versions": versions, "fqnames": fqnames,
            "interfaces": interfaces, "optional": hal.attrib.get("optional"),
            "max_level": hal.attrib.get("max-level"),
            "transport": text_of(hal.find("transport")),
        })
    record["hal_count"] = len(hals)
    record["hals"] = hals
    return record

def parse_framework_matrix(path: Path) -> dict[str, Any]:
    """Parse only the framework FCM facts needed for a static merge inventory."""
    record: dict[str, Any] = {
        "path": str(path),
        "size": path.stat().st_size,
        "sha256": sha256(path),
        "parse": "ok",
    }
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        record.update({"parse": "error", "error": str(exc)})
        return record

    if root.tag.rsplit("}", 1)[-1] != "compatibility-matrix":
        record.update({"parse": "ignored", "reason": "root is not compatibility-matrix"})
        return record
    if root.attrib.get("type") not in (None, "framework"):
        record.update({"parse": "ignored", "reason": "matrix type is not framework"})
        return record

    level_text = root.attrib.get("level")
    record["level"] = level_text
    try:
        record["level_numeric"] = int(level_text) if level_text is not None else None
    except ValueError:
        record["level_numeric"] = None

    hals: list[dict[str, Any]] = []
    for hal in root.findall("./hal"):
        interface_records = []
        for interface in hal.findall("./interface"):
            interface_records.append({
                "name": text_of(interface.find("name")),
                "instances": [
                    x.text.strip() for x in interface.findall("instance")
                    if x.text and x.text.strip()
                ],
                "regex_instances": [
                    x.text.strip() for x in interface.findall("regex-instance")
                    if x.text and x.text.strip()
                ],
            })
        version_values = [
            x.text.strip() for x in hal.findall("version")
            if x.text and x.text.strip()
        ]
        hals.append({
            "format": hal.attrib.get("format", "hidl/default"),
            "name": text_of(hal.find("name")),
            "versions": version_values,
            "optional": hal.attrib.get("optional", "false").lower() == "true",
            "interfaces": interface_records,
        })

    record["hal_count"] = len(hals)
    record["hals"] = hals
    record["kernel_requirement_count"] = len(root.findall("./kernel"))
    record["has_sepolicy_requirement"] = root.find("./sepolicy") is not None
    record["has_avb_requirement"] = root.find("./avb") is not None
    return record

def parse_init_file(path: Path, partition: str, partition_root: Path) -> dict[str, Any]:
    rel = str(path.relative_to(partition_root))
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        return {"partition": partition, "path": rel, "error": str(exc)}
    imports: list[str] = []
    services: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    for number, raw in enumerate(lines, start=1):
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if not line[0].isspace():
            current = None
            stripped = line.strip()
            if stripped.startswith("import "):
                imports.append(stripped[7:].strip())
                continue
            match = re.match(r"service\s+(\S+)\s+(.+)$", stripped)
            if match:
                command = match.group(2).split()
                current = {
                    "name": match.group(1), "command": command,
                    "binary": command[0] if command else None,
                    "line": number, "options": {}, "flags": [],
                }
                services.append(current)
            continue
        if current is None:
            continue
        parts = line.strip().split()
        if not parts:
            continue
        key = parts[0]
        if key in {
            "disabled", "oneshot", "critical", "override", "updatable",
            "reboot_on_failure", "enter_namespace",
        }:
            current["flags"].append(key)
        elif key in {
            "class", "user", "group", "seclabel", "interface", "socket",
            "capabilities", "writepid", "oom_score_adjust", "namespace",
            "priority", "task_profiles", "restart_period",
        }:
            current["options"].setdefault(key, []).append(" ".join(parts[1:]))
    return {
        "partition": partition, "path": rel, "sha256": sha256(path),
        "imports": imports, "services": services,
    }

def classify_service(service: dict[str, Any]) -> str:
    name = str(service.get("name") or "")
    binary = str(service.get("binary") or "")
    if name in CORE_SERVICE_NAMES:
        return "core_framework_or_runtime"
    joined = name + " " + binary
    for category, pattern in SERVICE_CATEGORIES.items():
        if pattern.search(joined):
            return category
    return "other_vendor_or_init"

def audit(root: Path, matrix_root: Path | None) -> dict[str, Any]:
    partitions: dict[str, Any] = {}
    all_vintf: list[dict[str, Any]] = []
    all_init: list[dict[str, Any]] = []
    all_properties: dict[str, str] = {}
    warnings: list[str] = []

    for name in PARTITIONS:
        part = locate_partition(root, name)
        if part is None:
            warnings.append(f"partition directory not supplied: {name}")
            continue
        properties, property_sources = parse_properties(part)
        for key, value in properties.items():
            all_properties.setdefault(key, value)

        vintf_files = sorted(
            p for p in part.rglob("*.xml")
            if "vintf" in {piece.lower() for piece in p.relative_to(part).parts}
            and ("manifest" in p.name.lower() or "compatibility_matrix" in p.name.lower())
        )
        vintf_records = [parse_vintf_file(p, name, part) for p in vintf_files]

        init_files: set[Path] = set()
        for sub in ("etc/init", "etc/init/hw"):
            directory = part / sub
            if directory.is_dir():
                init_files.update(p for p in directory.rglob("*.rc") if p.is_file())
        init_files.update(p for p in part.glob("init*.rc") if p.is_file())
        init_records = [parse_init_file(p, name, part) for p in sorted(init_files)]

        linker_files = [
            p for p in part.rglob("*")
            if p.is_file() and (
                p.name.startswith("ld.config.")
                or p.name.startswith("linker.config")
                or p.name.startswith("public.libraries")
                or p.name in {"plat_sepolicy_vers.txt", "vendor_sepolicy_vers.txt"}
            )
        ]
        partitions[name] = {
            "root": str(part),
            "build_properties": properties,
            "build_prop_sources": property_sources,
            "vintf_file_count": len(vintf_records),
            "init_rc_count": len(init_records),
            "linker_and_sepolicy_inputs": [
                {"path": str(p.relative_to(part)), "size": p.stat().st_size, "sha256": sha256(p)}
                for p in sorted(linker_files)
            ],
        }
        all_vintf.extend(vintf_records)
        all_init.extend(init_records)

    target_levels: list[dict[str, Any]] = []
    device_matrix_schema: list[dict[str, Any]] = []
    framework_levels: set[str] = set()
    framework_matrix_records: list[dict[str, Any]] = []
    for record in all_vintf:
        if record.get("parse") != "ok":
            continue
        if record.get("root") == "manifest" and record.get("type") == "device":
            if record.get("target_level") is not None:
                target_levels.append({
                    "partition": record["partition"], "path": record["path"],
                    "target_level": record["target_level"],
                })
        if record.get("root") == "compatibility-matrix" and record.get("type") == "device":
            device_matrix_schema.append({
                "partition": record["partition"], "path": record["path"],
                "schema_version": record.get("schema_version"),
                "note": "Root version is XML schema version, not device Target FCM level.",
            })
    if matrix_root is not None:
        if not matrix_root.is_dir():
            raise ValueError(f"framework matrix root is not a directory: {matrix_root}")
        for matrix_path in sorted(matrix_root.glob("compatibility_matrix.*.xml")):
            matrix_record = parse_framework_matrix(matrix_path)
            if matrix_record.get("parse") != "ok":
                continue
            framework_matrix_records.append(matrix_record)
            if matrix_record.get("level") is not None:
                framework_levels.add(str(matrix_record["level"]))

    # Device-declared Vendor/ODM HALs that are absent from every global
    # Android 17 framework FCM may need an optional device-specific framework
    # matrix entry. This is inventory only; exact checkvintf still decides.
    framework_hal_keys = {
        (str(hal.get("format") or "hidl/default"), str(hal.get("name") or ""))
        for matrix_record in framework_matrix_records
        for hal in matrix_record.get("hals", [])
        if hal.get("name")
    }
    device_manifest_hals: list[dict[str, Any]] = []
    for vintf_record in all_vintf:
        if vintf_record.get("parse") != "ok":
            continue
        if vintf_record.get("partition") not in {"vendor", "odm"}:
            continue
        if vintf_record.get("root") != "manifest":
            continue
        for hal in vintf_record.get("hals", []):
            if hal.get("name"):
                device_manifest_hals.append({
                    "partition": vintf_record["partition"],
                    "path": vintf_record["path"],
                    **hal,
                })

    vendor_hals_missing_from_global_fcm: list[dict[str, Any]] = []
    seen_unmapped: set[tuple[str, str, str, tuple[str, ...]]] = set()
    for hal in device_manifest_hals:
        key = (str(hal.get("format") or "hidl/default"), str(hal.get("name") or ""))
        if key in framework_hal_keys:
            continue
        interface_signature = tuple(
            sorted(
                f"{item.get('name')}={','.join(item.get('instances', []))}"
                for item in hal.get("interfaces", [])
            )
        )
        identity = (key[0], key[1], str(hal.get("partition")), interface_signature)
        if identity in seen_unmapped:
            continue
        seen_unmapped.add(identity)
        vendor_hals_missing_from_global_fcm.append(hal)

    vendor_main_manifest = next(
        (
            record for record in all_vintf
            if record.get("partition") == "vendor"
            and record.get("path") == "etc/vintf/manifest.xml"
            and record.get("root") == "manifest"
        ),
        None,
    )
    vendor_main_manifest_status = (
        vendor_main_manifest.get("parse", "missing")
        if vendor_main_manifest is not None else "missing"
    )

    service_records: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()
    for init_file in all_init:
        for service in init_file.get("services", []):
            category = classify_service(service)
            counts[category] += 1
            service_records.append({
                "partition": init_file["partition"], "rc": init_file["path"],
                **service, "category": category,
            })

    if not target_levels:
        warnings.append("No merged device manifest target-level found; do not infer it from compatibility_matrix.xml version=2.0.")
    elif len({entry["target_level"] for entry in target_levels}) > 1:
        warnings.append("Conflicting device manifest target-level values found; resolve manifest merge/override order.")

    target_level_values = {str(entry["target_level"]) for entry in target_levels}
    framework_matrix_merge_policy = (
        "Android 17 libvintf: FCM levels below the device target level contribute "
        "kernel requirements when a kernel FCM level is known; the exact target-level "
        "matrix contributes mandatory requirements; higher FCM levels are merged as "
        "optional requirements. Absence of an exact same-numbered FCM file alone is "
        "not a VINTF NO-GO."
    )
    if not target_levels:
        level_match_status = "UNKNOWN_DEVICE_TARGET_LEVEL"
    elif len(target_level_values) > 1:
        level_match_status = "CONFLICTING_DEVICE_TARGET_LEVELS"
    elif matrix_root is None:
        level_match_status = "NOT_EVALUATED_NO_ANDROID17_MATRIX_ROOT"
    else:
        target_level = next(iter(target_level_values))
        if target_level in framework_levels:
            level_match_status = "EXACT_TARGET_MATRIX_PRESENT"
        else:
            try:
                target_numeric = int(target_level)
                numeric_levels = sorted(
                    int(level) for level in framework_levels if str(level).isdigit()
                )
            except ValueError:
                target_numeric = None
                numeric_levels = []
            if target_numeric is None:
                level_match_status = "NO_EXACT_MATRIX_TARGET_LEVEL_FORMAT_UNRESOLVED"
            else:
                higher_levels = [level for level in numeric_levels if level > target_numeric]
                lower_levels = [level for level in numeric_levels if level < target_numeric]
                if higher_levels:
                    level_match_status = "NO_EXACT_MATRIX_HIGHER_FCMS_OPTIONAL"
                elif lower_levels:
                    level_match_status = "NO_EXACT_MATRIX_ONLY_LOWER_FCMS_KERNEL_RULES"
                else:
                    level_match_status = "NO_EXACT_MATRIX_NO_OTHER_FCMS_LEVELS"

    target_numeric = None
    if len(target_level_values) == 1:
        try:
            target_numeric = int(next(iter(target_level_values)))
        except ValueError:
            target_numeric = None

    effective_framework_hal_requirements: list[dict[str, Any]] = []
    for matrix_record in framework_matrix_records:
        matrix_level = matrix_record.get("level_numeric")
        for hal in matrix_record.get("hals", []):
            if target_numeric is None or matrix_level is None:
                requirement_class = "UNCLASSIFIED_TARGET_LEVEL"
            elif matrix_level < target_numeric:
                requirement_class = "LOWER_FCM_KERNEL_RULES_ONLY"
            elif matrix_level == target_numeric:
                requirement_class = (
                    "OPTIONAL_IN_EXACT_TARGET_FCM"
                    if hal.get("optional") else "MANDATORY_IN_EXACT_TARGET_FCM"
                )
            else:
                requirement_class = "OPTIONAL_HIGHER_FCM"
            effective_framework_hal_requirements.append({
                "matrix_file": matrix_record.get("path"),
                "matrix_level": matrix_record.get("level"),
                "requirement_class": requirement_class,
                **hal,
            })

    mandatory_hal_count = sum(
        1 for item in effective_framework_hal_requirements
        if item["requirement_class"] == "MANDATORY_IN_EXACT_TARGET_FCM"
    )
    optional_hal_count = sum(
        1 for item in effective_framework_hal_requirements
        if item["requirement_class"] in {
            "OPTIONAL_IN_EXACT_TARGET_FCM", "OPTIONAL_HIGHER_FCM"
        }
    )
    exact_target_matrix_present = (
        target_numeric is not None
        and any(record.get("level_numeric") == target_numeric for record in framework_matrix_records)
    )
    framework_matrix_merge_summary = {
        "target_level": next(iter(target_level_values)) if len(target_level_values) == 1 else None,
        "exact_target_matrix_present": exact_target_matrix_present,
        "mandatory_hal_requirement_count": mandatory_hal_count,
        "optional_hal_requirement_count": optional_hal_count,
        "fcm_levels_scanned": sorted(framework_levels),
        "policy": (
            "Android17 libvintf: exact target FCM HALs are mandatory; higher FCM HALs "
            "are optional; lower FCMs contribute kernel requirements when kernel FCM is known."
        ),
        "note": (
            "Static source-matrix inventory only. Does not run libvintf or prove device compatibility."
        ),
    }

    return {
        "schema": "dby-w09-android-boot-input-audit-v1",
        "scope": "static-local-metadata-only",
        "input_root": str(root),
        "framework_matrix_root_used": str(matrix_root) if matrix_root is not None else None,
        "properties": all_properties,
        "device_target_level_candidates": target_levels,
        "device_compatibility_matrix_schema_versions": device_matrix_schema,
        "framework_fcm_levels_found": sorted(framework_levels),
        "framework_matrix_records": framework_matrix_records,
        "effective_framework_hal_requirements": effective_framework_hal_requirements,
        "framework_matrix_merge_summary": framework_matrix_merge_summary,
        "vendor_main_manifest_status": vendor_main_manifest_status,
        "vendor_device_manifest_hals": device_manifest_hals,
        "vendor_hals_missing_from_global_fcm": vendor_hals_missing_from_global_fcm,
        "vendor_hals_missing_from_global_fcm_count": len(vendor_hals_missing_from_global_fcm),
        "framework_matrix_merge_policy": framework_matrix_merge_policy,
        "framework_matrix_target_level_match": level_match_status,
        "partitions": partitions,
        "vintf_files": all_vintf,
        "init_files": all_init,
        "init_services": service_records,
        "init_service_category_counts": dict(sorted(counts.items())),
        "warnings": warnings,
    }

def make_markdown(data: dict[str, Any]) -> str:
    props = data.get("properties", {})
    lines = [
        "# DBY-W09 Android boot-input audit", "",
        "**Evidence level:** static local metadata inventory only. This is not a target libvintf compatibility check or boot test.",
        "", "## Framework and Vendor identity", "",
        "| Property | Value |", "|---|---|",
    ]
    for key in PROPERTY_KEYS:
        lines.append(f"| {key} | {props.get(key, 'UNKNOWN')} |")
    lines.extend([
        "", f"- Device manifest target-level candidates: {json.dumps(data.get('device_target_level_candidates', []), ensure_ascii=False)}",
        f"- Device compatibility-matrix schema versions: {json.dumps(data.get('device_compatibility_matrix_schema_versions', []), ensure_ascii=False)}",
        f"- Framework FCM levels found: {', '.join(data.get('framework_fcm_levels_found', [])) or 'none found'}",
        f"- Static matrix-merge indicator: **{data.get('framework_matrix_target_level_match')}**",
        f"- Matrix merge summary: {json.dumps(data.get('framework_matrix_merge_summary', {}), ensure_ascii=False)}",
        f"- Mandatory HAL requirements at exact target FCM: {data.get('framework_matrix_merge_summary', {}).get('mandatory_hal_requirement_count', 0)}",
        f"- Optional HAL requirements from higher FCMs: {data.get('framework_matrix_merge_summary', {}).get('optional_hal_requirement_count', 0)}",
        f"- Matrix merge policy: {data.get('framework_matrix_merge_policy')}",
        "", "The compatibility-matrix root version is an XML schema version; do not treat it as target-level.",
        "", "## Init service inventory", "", "| Category | Count |", "|---|---:|",
    ])
    for category, count in data.get("init_service_category_counts", {}).items():
        lines.append(f"| {category} | {count} |")
    lines.extend([
        "", "Service classifications are investigation hints only. This tool does not decide which services are safe to disable.",
        "", "## Mandatory HAL requirements from the exact target FCM", "",
    ])
    mandatory_hals = [
        item for item in data.get("effective_framework_hal_requirements", [])
        if item.get("requirement_class") == "MANDATORY_IN_EXACT_TARGET_FCM"
    ]
    if not mandatory_hals:
        lines.append("- No mandatory HAL entries were identified by the static exact-target FCM inventory.")
    for item in mandatory_hals:
        interface_parts = []
        for interface in item.get("interfaces", []):
            instances = interface.get("instances", []) + interface.get("regex_instances", [])
            interface_parts.append(
                f"{interface.get('name') or '?'}[{', '.join(instances) or 'instances unspecified'}]"
            )
        lines.append(
            f"- {item.get('format')} {item.get('name')} versions={','.join(item.get('versions', [])) or 'unspecified'} "
            f"interfaces={'; '.join(interface_parts) or 'unspecified'} "
            f"(FCM {item.get('matrix_level')})"
        )
    lines.extend([
        "",
        "This list shows framework-matrix declarations only. It is not a device-manifest match, checkvintf result, runtime service check, or boot test.",
        "",
        "## Vendor/ODM HALs absent from global Android 17 FCM files",
        "",
        f"- Main Vendor manifest parse status: **{data.get('vendor_main_manifest_status', 'unknown')}**",
        f"- Device HAL declarations recovered from supplied Vendor/ODM text files: **{len(data.get('vendor_device_manifest_hals', []))}**",
        f"- HAL declarations with no package+format name match in any supplied Android 17 FCM: **{data.get('vendor_hals_missing_from_global_fcm_count', 0)}**",
        "",
    ])
    unmapped = data.get("vendor_hals_missing_from_global_fcm", [])
    if not unmapped:
        lines.append("- None found in the supplied, parseable Vendor/ODM manifest inputs.")
    for hal in unmapped:
        versions = ",".join(hal.get("versions", [])) or "unspecified"
        interfaces = "; ".join(
            f"{item.get('name')}[{', '.join(item.get('instances', []))}]"
            for item in hal.get("interfaces", [])
        ) or "unspecified"
        lines.append(
            f"- {hal.get('partition')}:{hal.get('path')} — {hal.get('format')} "
            f"{hal.get('name')} versions={versions}; interfaces={interfaces}"
        )
    lines.extend([
        "",
        "These are candidates for review in DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE. "
        "A device-specific framework matrix may register such vendor HALs as optional; "
        "do not generate it from a partial Vendor manifest, and do not mark HALs required "
        "without evidence. The Android build rejects required HALs in this device-specific matrix.",
        "",
        "## Warnings", "",
    ])
    warnings = data.get("warnings", [])
    lines.extend([f"- {item}" for item in warnings] if warnings else ["- None from the static scan."])
    lines.extend([
        "", "## Required next validation", "",
        "1. Resolve the merged vendor+ODM device manifest and its exact target-level.",
        "2. Run the exact DerpFest Android 17 checkvintf/target libvintf against the unmodified device manifest and built system/product/system_ext framework manifests.",
        "3. If it fails, isolate the exact required HAL or duplicate declaration before changing any manifest.",
        "4. Keep original Vendor/ODM/CUST/HW_PRODUCT images unchanged unless a specific, evidence-backed blocker proves a change is required.",
        "5. Compare init service startup failures from captured logs before classifying any service as optional.", "",
    ])
    return "\n".join(lines)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="Parent directory containing extracted system/vendor/odm/cust/hw_product")
    parser.add_argument("--out", required=True, type=Path, help="New empty output directory; existing paths are rejected")
    parser.add_argument("--framework-matrix-root", type=Path, help="Optional compatibility_matrices directory from the exact DerpFest Android 17 source/build. Do not point this at the original HOS4.3 system.")
    args = parser.parse_args()
    root = args.root.resolve()
    out = args.out.resolve()
    if not root.is_dir():
        parser.error(f"--root is not a directory: {root}")
    if out.exists():
        parser.error(f"--out already exists; refusing to overwrite: {out}")
    data = audit(root, args.framework_matrix_root.resolve() if args.framework_matrix_root else None)
    out.mkdir(parents=True)
    json_path = out / "android_boot_input_audit.json"
    md_path = out / "android_boot_input_audit.md"
    json_path.write_text(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    md_path.write_text(make_markdown(data), encoding="utf-8")
    print(f"wrote: {json_path}")
    print(f"wrote: {md_path}")
    print(f"device_target_level={data['device_target_level_candidates'] or 'UNKNOWN'}")
    print(f"framework_fcm_levels={data['framework_fcm_levels_found']}")
    print(f"init_services={len(data['init_services'])}")
    print("READ-ONLY: input partitions were not modified; no binaries were copied.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
