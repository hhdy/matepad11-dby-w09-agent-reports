#!/usr/bin/env python3
"""Read-only inventory of extracted DBY-W09 Android partitions for Android 17 boot.

Input is an already-extracted directory tree containing any of:
  <root>/system, <root>/vendor, <root>/odm, <root>/cust, <root>/hw_product

The script never mounts or modifies images and never copies proprietary binaries.
It reads text metadata only (build.prop, VINTF XML, init rc and linker config),
then emits a local JSON/Markdown inventory. Do not publish its output unredacted.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from typing import Any

PARTITIONS = ("system", "vendor", "odm", "cust", "hw_product")
PROPERTY_KEYS = (
    "ro.build.version.release",
    "ro.build.version.sdk",
    "ro.system.build.version.release",
    "ro.system.build.version.sdk",
    "ro.vendor.build.version.release",
    "ro.vendor.build.version.sdk",
    "ro.product.first_api_level",
    "ro.vendor.api_level",
    "ro.vndk.version",
    "ro.product.vndk.version",
    "ro.apex.updatable",
    "ro.treble.enabled",
    "ro.board.platform",
    "ro.boot.dynamic_partitions",
    "ro.build.type",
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


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def text_of(node: ET.Element | None) -> str | None:
    if node is None or node.text is None:
        return None
    value = node.text.strip()
    return value or None


def text_children(node: ET.Element, child_name: str) -> list[str]:
    return [
        child.text.strip()
        for child in node.findall(child_name)
        if child.text and child.text.strip()
    ]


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


def parse_hal(hal: ET.Element) -> dict[str, Any]:
    interfaces: list[dict[str, Any]] = []
    for interface in hal.findall("./interface"):
        interfaces.append({
            "name": text_of(interface.find("name")),
            "instances": text_children(interface, "instance"),
            "regex_instances": text_children(interface, "regex-instance"),
        })
    return {
        "format": hal.attrib.get("format", "hidl/default"),
        "name": text_of(hal.find("name")),
        "versions": [
            item.strip()
            for node in hal.findall("version")
            if node.text
            for item in node.text.split(",")
            if item.strip()
        ],
        "fqnames": text_children(hal, "fqname"),
        "interfaces": interfaces,
        # Retained as source metadata only. Android 16+ libvintf ignores this
        # attribute when evaluating matrix HAL presence/compatibility.
        "optional_attribute": hal.attrib.get("optional"),
        "max_level": hal.attrib.get("max-level"),
        "transport": text_of(hal.find("transport")),
    }


def parse_vintf_file(path: Path, partition: str, partition_root: Path) -> dict[str, Any]:
    rel = str(path.relative_to(partition_root))
    record: dict[str, Any] = {
        "partition": partition,
        "path": rel,
        "size": path.stat().st_size,
        "sha256": sha256(path),
        "parse": "ok",
    }
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        record.update({"parse": "error", "error": str(exc)})
        return record

    record["root"] = local_name(root.tag)
    record["schema_version"] = root.attrib.get("version")
    record["type"] = root.attrib.get("type")
    target_level = root.attrib.get("target-level") or root.attrib.get("target_level")
    if target_level is None:
        target_level = text_of(root.find("target-level"))
    if target_level is not None:
        record["target_level"] = target_level
    if "level" in root.attrib:
        record["fcm_level"] = root.attrib["level"]

    hals = [parse_hal(hal) for hal in root.findall("./hal")]
    record["hal_count"] = len(hals)
    record["hals"] = hals
    return record


def parse_framework_matrix(path: Path) -> dict[str, Any]:
    """Parse framework FCM declarations from an explicitly supplied Android 17 matrix tree."""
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

    if local_name(root.tag) != "compatibility-matrix":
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

    hals = [parse_hal(hal) for hal in root.findall("./hal")]
    record["hal_count"] = len(hals)
    record["hals"] = hals
    kernel_requirements = []
    for kernel in root.findall("./kernel"):
        kernel_requirements.append({
            "version_attribute": kernel.attrib.get("version"),
            "raw_xml": ET.tostring(kernel, encoding="unicode"),
        })
    record["kernel_requirement_count"] = len(kernel_requirements)
    record["kernel_requirements"] = kernel_requirements
    record["has_sepolicy_requirement"] = root.find("./sepolicy") is not None
    record["has_avb_requirement"] = root.find("./avb") is not None
    return record


def aggregate_device_manifest_hals(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Merge duplicate HAL declarations across Vendor/ODM main manifests and fragments."""
    groups: dict[tuple[str, str], dict[str, Any]] = {}
    for record in records:
        for hal in record.get("hals", []):
            name = str(hal.get("name") or "")
            fmt = str(hal.get("format") or "hidl/default")
            if not name:
                continue
            key = (fmt, name)
            item = groups.setdefault(key, {
                "format": fmt,
                "name": name,
                "versions": set(),
                "fqnames": set(),
                "interfaces": {},
                "source_files": set(),
                "partitions": set(),
                "optional_attributes_seen": set(),
                "transports": set(),
            })
            item["partitions"].add(str(record["partition"]))
            item["source_files"].add(f"{record['partition']}:{record['path']}")
            item["versions"].update(str(v) for v in hal.get("versions", []) if v)
            item["fqnames"].update(str(v) for v in hal.get("fqnames", []) if v)
            if hal.get("optional_attribute") is not None:
                item["optional_attributes_seen"].add(str(hal["optional_attribute"]))
            if hal.get("transport"):
                item["transports"].add(str(hal["transport"]))

            for interface in hal.get("interfaces", []):
                interface_name = str(interface.get("name") or "")
                if not interface_name:
                    continue
                interface_record = item["interfaces"].setdefault(interface_name, {
                    "name": interface_name,
                    "instances": set(),
                    "regex_instances": set(),
                })
                interface_record["instances"].update(
                    str(v) for v in interface.get("instances", []) if v
                )
                interface_record["regex_instances"].update(
                    str(v) for v in interface.get("regex_instances", []) if v
                )

    result: list[dict[str, Any]] = []
    for key in sorted(groups):
        item = groups[key]
        result.append({
            "format": item["format"],
            "name": item["name"],
            "versions": sorted(item["versions"]),
            "fqnames": sorted(item["fqnames"]),
            "interfaces": [
                {
                    "name": name,
                    "instances": sorted(interface["instances"]),
                    "regex_instances": sorted(interface["regex_instances"]),
                }
                for name, interface in sorted(item["interfaces"].items())
            ],
            "source_files": sorted(item["source_files"]),
            "partitions": sorted(item["partitions"]),
            "optional_attributes_seen": sorted(item["optional_attributes_seen"]),
            "transports": sorted(item["transports"]),
        })
    return result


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
                    "name": match.group(1),
                    "command": command,
                    "binary": command[0] if command else None,
                    "line": number,
                    "options": {},
                    "flags": [],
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
        "partition": partition,
        "path": rel,
        "sha256": sha256(path),
        "imports": imports,
        "services": services,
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


def parse_fstab_candidates(partition: str, part: Path) -> list[dict[str, Any]]:
    """Inventory partition fstab files that may shadow ramdisk suffix aliases."""
    records: list[dict[str, Any]] = []
    for path in sorted(part.rglob("fstab.*")):
        if not path.is_file():
            continue
        rel = path.relative_to(part)
        # GetFstabPath checks these partition-level etc locations before the
        # root of the first-stage ramdisk. Keep only the known precedence paths.
        if len(rel.parts) != 2 or rel.parts[0] != "etc":
            continue
        suffix = path.name[len("fstab."):]
        if not suffix:
            continue
        try:
            raw = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            records.append({
                "partition": partition,
                "path": str(rel),
                "suffix": suffix,
                "parse": "error",
                "error": str(exc),
            })
            continue
        mounts: list[str] = []
        for line in raw.splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            fields = stripped.split()
            if len(fields) >= 2:
                mounts.append(fields[1])
        records.append({
            "partition": partition,
            "path": str(rel),
            "suffix": suffix,
            "size": path.stat().st_size,
            "sha256": sha256(path),
            "mount_points": sorted(set(mounts)),
            "parse": "ok",
            "shadow_order": {"odm": 1, "vendor": 2, "system": 3}.get(partition, 99),
        })
    return records


def audit(root: Path, matrix_root: Path | None) -> dict[str, Any]:
    partitions: dict[str, Any] = {}
    all_vintf: list[dict[str, Any]] = []
    all_init: list[dict[str, Any]] = []
    all_properties: dict[str, str] = {}
    properties_by_partition: dict[str, dict[str, str]] = {}
    sepolicy_version_files: list[dict[str, Any]] = []
    fstab_candidates: list[dict[str, Any]] = []
    warnings: list[str] = []

    for name in PARTITIONS:
        part = locate_partition(root, name)
        if part is None:
            warnings.append(f"partition directory not supplied: {name}")
            continue

        properties, property_sources = parse_properties(part)
        properties_by_partition[name] = properties
        for key, value in properties.items():
            all_properties.setdefault(key, value)

        for policy_name in ("plat_sepolicy_vers.txt", "vendor_sepolicy_vers.txt"):
            for policy_path in sorted(part.rglob(policy_name)):
                try:
                    policy_text = policy_path.read_text(encoding="utf-8", errors="replace")
                except OSError as exc:
                    sepolicy_version_files.append({
                        "partition": name,
                        "path": str(policy_path.relative_to(part)),
                        "parse": "error",
                        "error": str(exc),
                    })
                    continue
                version_values = [
                    line.strip() for line in policy_text.splitlines()
                    if line.strip() and not line.strip().startswith("#")
                ]
                sepolicy_version_files.append({
                    "partition": name,
                    "path": str(policy_path.relative_to(part)),
                    "size": policy_path.stat().st_size,
                    "sha256": sha256(policy_path),
                    "values": version_values,
                    "parse": "ok" if version_values else "empty",
                })

        fstab_candidates.extend(parse_fstab_candidates(name, part))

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
            "sepolicy_version_files": [
                entry for entry in sepolicy_version_files
                if entry.get("partition") == name
            ],
            "vintf_file_count": len(vintf_records),
            "init_rc_count": len(init_records),
            "linker_and_sepolicy_inputs": [
                {
                    "path": str(p.relative_to(part)),
                    "size": p.stat().st_size,
                    "sha256": sha256(p),
                }
                for p in sorted(linker_files)
            ],
        }
        all_vintf.extend(vintf_records)
        all_init.extend(init_records)

    fstab_shadow_risks: list[dict[str, Any]] = []
    for suffix in ("default", "qcom"):
        earlier = [
            item for item in fstab_candidates
            if item.get("suffix") == suffix
            and item.get("partition") in {"odm", "vendor", "system"}
            and item.get("parse") == "ok"
        ]
        earlier.sort(key=lambda item: item.get("shadow_order", 99))
        for item in earlier:
            fstab_shadow_risks.append({
                **item,
                "risk": "PARTITION_FSTAB_PRECEDES_RAMDISK_ALIAS",
                "ramdisk_alias": "fstab." + suffix,
            })
    default_shadowed = any(item.get("suffix") == "default" for item in fstab_shadow_risks)
    qcom_shadowed = any(item.get("suffix") == "qcom" for item in fstab_shadow_risks)
    fstab_resolution = {
        "captured_boot_properties": {
            "ro.boot.fstab_suffix": "default",
            "ro.boot.hardware": "qcom",
            "evidence": "ROUND2 HOS4.3 static runtime capture; must be revalidated on R14",
        },
        "expected_ramdisk_aliases": ["fstab.default", "fstab.qcom"],
        "default_alias_partition_shadow": default_shadowed,
        "qcom_alias_partition_shadow": qcom_shadowed,
        "status": (
            "DEFAULT_ALIAS_SHADOW_RISK"
            if default_shadowed
            else "DEFAULT_ALIAS_NOT_SHADOWED_IN_SUPPLIED_PARTITIONS"
        ),
        "scope_note": (
            "Only extracted odm/vendor/system partition etc/fstab.* files are scanned. "
            "This does not inspect the final ramdisk, compiled system image, final live FDT, "
            "or runtime fs_mgr lookup."
        ),
    }

    target_levels: list[dict[str, Any]] = []
    device_matrix_schema: list[dict[str, Any]] = []
    for record in all_vintf:
        if record.get("parse") != "ok":
            continue
        if record.get("root") == "manifest" and record.get("type") == "device":
            if record.get("target_level") is not None:
                target_levels.append({
                    "partition": record["partition"],
                    "path": record["path"],
                    "target_level": record["target_level"],
                })
        if record.get("root") == "compatibility-matrix" and record.get("type") == "device":
            device_matrix_schema.append({
                "partition": record["partition"],
                "path": record["path"],
                "schema_version": record.get("schema_version"),
                "note": "Root version is XML schema version, not device Target FCM level.",
            })

    framework_levels: set[str] = set()
    framework_matrix_records: list[dict[str, Any]] = []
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

    target_level_values = {str(entry["target_level"]) for entry in target_levels}
    if not target_levels:
        level_status = "UNKNOWN_DEVICE_TARGET_LEVEL"
    elif len(target_level_values) > 1:
        level_status = "CONFLICTING_DEVICE_TARGET_LEVELS"
    elif matrix_root is None:
        level_status = "NOT_EVALUATED_NO_ANDROID17_MATRIX_ROOT"
    else:
        target_level = next(iter(target_level_values))
        if any(record.get("level") == target_level for record in framework_matrix_records):
            level_status = "EXACT_TARGET_MATRIX_PRESENT"
        else:
            try:
                target_numeric = int(target_level)
                numeric_levels = [
                    record.get("level_numeric")
                    for record in framework_matrix_records
                    if record.get("level_numeric") is not None
                ]
            except ValueError:
                target_numeric = None
                numeric_levels = []
            if target_numeric is None:
                level_status = "NO_EXACT_MATRIX_TARGET_LEVEL_FORMAT_UNRESOLVED"
            elif any(level > target_numeric for level in numeric_levels):
                level_status = "NO_EXACT_MATRIX_HIGHER_FCMS_MERGED_OPTIONALLY"
            elif any(level < target_numeric for level in numeric_levels):
                level_status = "NO_EXACT_MATRIX_ONLY_LOWER_FCMS_PRESENT"
            else:
                level_status = "NO_EXACT_MATRIX_NO_NUMERIC_FCMS_PRESENT"

    target_numeric = None
    if len(target_level_values) == 1:
        try:
            target_numeric = int(next(iter(target_level_values)))
        except ValueError:
            target_numeric = None

    fcm_hal_declarations: list[dict[str, Any]] = []
    common_matrix_hal_count = 0
    for matrix_record in framework_matrix_records:
        matrix_level = matrix_record.get("level_numeric")
        for hal in matrix_record.get("hals", []):
            if matrix_level is None:
                declaration_class = "COMMON_FRAMEWORK_MATRIX_DECLARATION"
                common_matrix_hal_count += 1
            elif target_numeric is None:
                declaration_class = "UNCLASSIFIED_TARGET_LEVEL"
            elif matrix_level < target_numeric:
                # Android libvintf does not import lower-level HAL declarations
                # into the target FCM set. Lower matrices contribute kernel
                # requirements only when the kernel FCM selection applies.
                declaration_class = "LOWER_FCM_HAL_NOT_MERGED"
            elif matrix_level == target_numeric:
                declaration_class = "EXACT_TARGET_FCM_DECLARATION"
            else:
                declaration_class = "HIGHER_FCM_OPTIONAL_MERGE"
            fcm_hal_declarations.append({
                "matrix_file": matrix_record.get("path"),
                "matrix_level": matrix_record.get("level"),
                "declaration_class": declaration_class,
                **hal,
            })

    lower_fcm_kernel_requirements = [
        {
            "matrix_file": matrix_record.get("path"),
            "matrix_level": matrix_record.get("level"),
            "kernel_requirements": matrix_record.get("kernel_requirements", []),
            "kernel_requirement_count": matrix_record.get("kernel_requirement_count", 0),
        }
        for matrix_record in framework_matrix_records
        if target_numeric is not None
        and matrix_record.get("level_numeric") is not None
        and matrix_record["level_numeric"] < target_numeric
        and matrix_record.get("kernel_requirement_count", 0) > 0
    ]

    # Android16+ removed MatrixHal optional semantics. Keep FCM HAL declarations
    # separate from kernel requirements and from actual runtime service needs.
    framework_merge_policy = (
        "Android17 libvintf combines framework FCMs by target-level: HAL declarations "
        "from lower FCM levels are not imported into the target-level HAL set; lower "
        "FCMs may contribute kernel requirements when the selected kernel FCM level "
        "requires them; the exact target FCM contributes normal declarations; higher "
        "FCM declarations are merged through addAllAsOptional. Android16+ ignores "
        "the XML HAL optional attribute; VTS/VSR and actual framework/runtime "
        "dependencies define required implementations."
    )
    framework_merge_summary = {
        "target_level": next(iter(target_level_values)) if len(target_level_values) == 1 else None,
        "exact_target_matrix_present": (
            target_numeric is not None
            and any(record.get("level_numeric") == target_numeric for record in framework_matrix_records)
        ),
        "fcm_levels_scanned": sorted(framework_levels),
        "common_framework_matrix_hal_declaration_count": common_matrix_hal_count,
        "exact_target_fcm_hal_declaration_count": sum(
            1 for item in fcm_hal_declarations
            if item["declaration_class"] == "EXACT_TARGET_FCM_DECLARATION"
        ),
        "higher_fcm_optional_hal_declaration_count": sum(
            1 for item in fcm_hal_declarations
            if item["declaration_class"] == "HIGHER_FCM_OPTIONAL_MERGE"
        ),
        "lower_fcm_hal_not_merged_count": sum(
            1 for item in fcm_hal_declarations
            if item["declaration_class"] == "LOWER_FCM_HAL_NOT_MERGED"
        ),
        "lower_fcm_kernel_matrix_count": len(lower_fcm_kernel_requirements),
        "lower_fcm_kernel_requirement_count": sum(
            item["kernel_requirement_count"] for item in lower_fcm_kernel_requirements
        ),
        "hal_requirements_enforced_by_libvintf_compatibility_check": False,
        "policy": framework_merge_policy,
        "note": (
            "Static matrix declaration inventory only. Lower-FCM HAL declarations are not target HAL requirements; "
            "Android16+ libvintf ignores the XML HAL optional attribute; VTS/VSR and runtime dependencies "
            "determine required implementations. Kernel FCM selection is not inferred because kernel FCM level is unknown."
        ),
    }

    vendor_device_manifest_hals: list[dict[str, Any]] = []
    for record in all_vintf:
        if record.get("parse") == "ok" and record.get("partition") in {"vendor", "odm"} and record.get("root") == "manifest":
            vendor_device_manifest_hals.append(record)
    aggregated_vendor_hals = aggregate_device_manifest_hals(vendor_device_manifest_hals)

    vendor_manifest_records = [
        record for record in all_vintf
        if record.get("partition") == "vendor"
        and record.get("path") == "etc/vintf/manifest.xml"
    ]
    vendor_main_manifest_status = (
        vendor_manifest_records[0].get("parse", "unknown")
        if vendor_manifest_records else "missing"
    )
    vendor_odm_manifest_parse_errors = [
        {
            "partition": record.get("partition"),
            "path": record.get("path"),
            "error": record.get("error"),
        }
        for record in all_vintf
        if record.get("partition") in {"vendor", "odm"}
        and record.get("parse") == "error"
    ]

    if matrix_root is None:
        global_fcm_comparison_status = "NOT_EVALUATED_NO_ANDROID17_MATRIX_ROOT"
        vendor_hals_missing_from_global_fcm: list[dict[str, Any]] = []
    else:
        global_fcm_comparison_status = "EVALUATED_STATICALLY"
        framework_hal_keys = {
            (str(hal.get("format") or "hidl/default"), str(hal.get("name") or ""))
            for matrix_record in framework_matrix_records
            for hal in matrix_record.get("hals", [])
            if hal.get("name")
        }
        vendor_hals_missing_from_global_fcm = [
            hal for hal in aggregated_vendor_hals
            if (str(hal.get("format") or "hidl/default"), str(hal.get("name") or "")) not in framework_hal_keys
        ]

    service_records: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()
    for init_file in all_init:
        for service in init_file.get("services", []):
            category = classify_service(service)
            counts[category] += 1
            service_records.append({
                "partition": init_file["partition"],
                "rc": init_file["path"],
                **service,
                "category": category,
            })

    if not target_levels:
        warnings.append("No device manifest target-level found; do not infer it from compatibility_matrix.xml version=2.0.")
    elif len(target_level_values) > 1:
        warnings.append("Conflicting device manifest target-level values found; resolve manifest merge/override order.")
    if vendor_main_manifest_status != "ok":
        warnings.append(f"Vendor main device manifest status is {vendor_main_manifest_status}; Vendor HAL inventory is incomplete.")
    if vendor_odm_manifest_parse_errors:
        warnings.append("One or more Vendor/ODM VINTF XML files failed to parse; private HAL allowlist inventory is incomplete.")
    if matrix_root is None:
        warnings.append("No Android 17 framework matrix root supplied; Vendor/ODM unmatched-HAL comparison is not evaluated.")

    service_records: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()
    for init_file in all_init:
        for service in init_file.get("services", []):
            category = classify_service(service)
            counts[category] += 1
            service_records.append({
                "partition": init_file["partition"],
                "rc": init_file["path"],
                **service,
                "category": category,
            })

    return {
        "schema": "dby-w09-android-boot-input-audit-v2",
        "scope": "static-local-metadata-only",
        "input_root": str(root),
        "framework_matrix_root_used": str(matrix_root) if matrix_root is not None else None,
        "properties": all_properties,
        "properties_by_partition": properties_by_partition,
        "vendor_vndk_properties": {
            key: {
                partition: properties_by_partition.get(partition, {}).get(key)
                for partition in ("vendor", "odm")
                if properties_by_partition.get(partition, {}).get(key) is not None
            }
            for key in (
                "ro.vndk.version", "ro.product.vndk.version",
                "ro.vendor.api_level", "ro.product.first_api_level",
                "ro.apex.updatable", "ro.treble.enabled",
            )
        },
        "sepolicy_version_files": sepolicy_version_files,
        "fstab_candidates": fstab_candidates,
        "fstab_shadow_risks": fstab_shadow_risks,
        "fstab_resolution": fstab_resolution,
        "property_sources": [
            {"partition": name, **entry}
            for name in PARTITIONS if name in partitions
            for entry in partitions[name]["build_prop_sources"]
        ],
        "device_target_level_candidates": target_levels,
        "device_compatibility_matrix_schema_versions": device_matrix_schema,
        "framework_fcm_levels_found": sorted(framework_levels),
        "framework_matrix_records": framework_matrix_records,
        "framework_fcm_hal_declarations": fcm_hal_declarations,
        "lower_fcm_kernel_requirements": lower_fcm_kernel_requirements,
        "framework_matrix_merge_summary": framework_merge_summary,
        "framework_matrix_merge_policy": framework_merge_policy,
        "framework_matrix_target_level_status": level_status,
        "vendor_main_manifest_status": vendor_main_manifest_status,
        "vendor_odm_manifest_parse_errors": vendor_odm_manifest_parse_errors,
        "vendor_device_manifest_hal_groups": aggregated_vendor_hals,
        "global_fcm_comparison_status": global_fcm_comparison_status,
        "vendor_hals_missing_from_global_fcm": vendor_hals_missing_from_global_fcm,
        "vendor_hals_missing_from_global_fcm_count": len(vendor_hals_missing_from_global_fcm),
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
        "# DBY-W09 Android boot-input audit",
        "",
        "**Evidence level:** static local metadata inventory only. This is not a target libvintf compatibility check or boot test.",
        "",
        "## Framework and Vendor identity",
        "",
        "| Property | Value |",
        "|---|---|",
    ]
    for key in PROPERTY_KEYS:
        lines.append(f"| {key} | {props.get(key, 'UNKNOWN')} |")
    lines.extend([
        "",
        f"- Device target-level candidates: {json.dumps(data.get('device_target_level_candidates', []), ensure_ascii=False)}",
        f"- Device compatibility-matrix XML schema versions: {json.dumps(data.get('device_compatibility_matrix_schema_versions', []), ensure_ascii=False)}",
        f"- Android17 framework FCM levels scanned: {', '.join(data.get('framework_fcm_levels_found', [])) or 'none found'}",
        f"- Target-level matrix status: **{data.get('framework_matrix_target_level_status')}**",
        f"- FCM merge summary: {json.dumps(data.get('framework_matrix_merge_summary', {}), ensure_ascii=False)}",
        "",
        "Do not confuse device compatibility-matrix root version=2.0 (XML schema version) with the device manifest target-level.",
        "",
        "## Vendor / ODM runtime properties",
        "",
        "| Property | Vendor / ODM values |",
        "|---|---|",
    ])
    for key, values in data.get("vendor_vndk_properties", {}).items():
        value_text = ", ".join(f"{partition}={value}" for partition, value in values.items()) or "UNKNOWN"
        lines.append(f"| {key} | {value_text} |")
    lines.extend([
        "",
        "## fstab suffix precedence / ramdisk shadow audit",
        "",
        f"- Captured ROUND2 suffix/hardware: {json.dumps(data.get('fstab_resolution', {}).get('captured_boot_properties', {}), ensure_ascii=False)}",
        f"- Expected ramdisk aliases: {', '.join(data.get('fstab_resolution', {}).get('expected_ramdisk_aliases', []))}",
        f"- Default alias shadow status: **{data.get('fstab_resolution', {}).get('status')}**",
        f"- qcom alias shadowed in supplied partitions: **{data.get('fstab_resolution', {}).get('qcom_alias_partition_shadow')}**",
        "",
    ])
    for item in data.get("fstab_shadow_risks", []):
        lines.append(
            f"- SHADOW RISK: {item.get('partition')}:{item.get('path')} precedes ramdisk alias {item.get('ramdisk_alias')} "
            f"(sha256={item.get('sha256', 'unavailable')})"
        )
    if not data.get("fstab_shadow_risks"):
        lines.append("- No ODM/Vendor/System /etc/fstab.default or /etc/fstab.qcom shadow candidate found in supplied partitions.")
    lines.extend([
        "",
        "This only inspects extracted partition files, not final ramdisk contents or live fs_mgr resolution. ROUND2 boot properties are HOS4.3 static evidence and must be preserved/rechecked on R14.",
        "",
        "## SELinux policy version evidence",
        "",
    ])
    policy_files = data.get("sepolicy_version_files", [])
    if not policy_files:
        lines.append("- No plat_sepolicy_vers.txt or vendor_sepolicy_vers.txt found in supplied partitions.")
    for item in policy_files:
        lines.append(
            f"- {item.get('partition')}:{item.get('path')} = {', '.join(item.get('values', [])) or item.get('parse', 'UNKNOWN')} "
            f"(sha256={item.get('sha256', 'unavailable')})"
        )
    lines.extend([
        "",
        "## Framework FCM HAL declarations",
        "",
        "| Classification | Count |",
        "|---|---:|",
    ])
    summary = data.get("framework_matrix_merge_summary", {})
    for key, label in [
        ("common_framework_matrix_hal_declaration_count", "Common device FCM"),
        ("exact_target_fcm_hal_declaration_count", "Exact target-level FCM"),
        ("higher_fcm_optional_hal_declaration_count", "Higher FCM merged as optional"),
        ("lower_fcm_hal_not_merged_count", "Lower FCM HAL declarations not merged"),
        ("lower_fcm_kernel_requirement_count", "Lower FCM kernel requirements captured"),
    ]:
        lines.append(f"| {label} | {summary.get(key, 0)} |")
    lines.extend([
        "",
        "These are matrix declarations, **not a mandatory boot-service list**. Lower FCM HAL declarations are not merged into target-level HAL requirements. Lower-level kernel requirements are reported separately because their application depends on the kernel FCM level, which is not yet known. Android16+ libvintf ignores the HAL XML optional attribute; actual required HALs are enforced by VTS/VSR and framework/runtime dependencies.",
        "",
        "## Vendor/ODM HALs absent from global Android17 FCM files",
        "",
        f"- Main Vendor manifest parse status: **{data.get('vendor_main_manifest_status', 'unknown')}**",
        f"- Vendor/ODM VINTF parse errors: **{len(data.get('vendor_odm_manifest_parse_errors', []))}**",
        f"- Global FCM comparison status: **{data.get('global_fcm_comparison_status')}**",
        f"- Aggregated Vendor/ODM HAL package+format groups: **{len(data.get('vendor_device_manifest_hal_groups', []))}**",
        f"- HAL groups with no package+format match in global Android17 FCM: **{data.get('vendor_hals_missing_from_global_fcm_count', 0)}**",
        "",
    ])
    unmapped = data.get("vendor_hals_missing_from_global_fcm", [])
    if not unmapped:
        lines.append("- None found in the supplied, parseable Vendor/ODM manifests, or comparison not evaluated.")
    for hal in unmapped:
        versions = ", ".join(hal.get("versions", [])) or "unspecified"
        interface_text = "; ".join(
            f"{item.get('name')}[{', '.join(item.get('instances', []))}]"
            for item in hal.get("interfaces", [])
        ) or "unspecified"
        lines.append(
            f"- {hal.get('format')} {hal.get('name')} versions={versions}; "
            f"interfaces={interface_text}; sources={', '.join(hal.get('source_files', []))}"
        )
    lines.extend([
        "",
        "These names may need registration in DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE to satisfy checkUnusedHals. This device-specific matrix is a recognition/allowlist surface, not a boot-service switch. Android16+ libvintf ignores the XML optional attribute; VTS/VSR and actual framework dependencies decide which implementations must exist.",
        "",
        "## Init service inventory",
        "",
        "| Category | Count |",
        "|---|---:|",
    ])
    for category, count in data.get("init_service_category_counts", {}).items():
        lines.append(f"| {category} | {count} |")
    lines.extend([
        "",
        "Service classifications are investigation hints only. This tool does not decide which services are safe to disable.",
        "",
        "## Warnings",
        "",
    ])
    warnings = data.get("warnings", [])
    lines.extend([f"- {item}" for item in warnings] if warnings else ["- None from the static scan."])
    lines.extend([
        "",
        "## Required next validation",
        "",
        "1. Resolve the merged Vendor+ODM device manifest and exact target-level.",
        "2. Supply the exact DerpFest Android17 framework matrix directory, then compare complete Vendor/ODM HAL declarations against it. Lower FCM HALs must not be counted as target-level HAL requirements; lower kernel requirements depend on the kernel FCM level.",
        "3. Register unmatched device-specific HAL packages in DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE only after a complete manifest audit; do not use optional=true as a boot-service switch.",
        "4. Run exact DerpFest target checkvintf / libvintf and review VTS/VSR requirements separately.",
        "5. Compare init-service startup failures from logs before deferring any service.",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        required=True,
        type=Path,
        help="Parent directory containing extracted system/vendor/odm/cust/hw_product",
    )
    parser.add_argument(
        "--out",
        required=True,
        type=Path,
        help="New empty output directory; existing paths are rejected",
    )
    parser.add_argument(
        "--framework-matrix-root",
        type=Path,
        help="Optional compatibility_matrices directory from exact DerpFest Android17 source/build; never point at original HOS12 system matrices",
    )
    args = parser.parse_args()

    root = args.root.resolve()
    out = args.out.resolve()
    if not root.is_dir():
        parser.error(f"--root is not a directory: {root}")
    if out.exists():
        parser.error(f"--out already exists; refusing to overwrite: {out}")
    if args.framework_matrix_root is not None and not args.framework_matrix_root.is_dir():
        parser.error(f"--framework-matrix-root is not a directory: {args.framework_matrix_root}")

    data = audit(root, args.framework_matrix_root.resolve() if args.framework_matrix_root else None)
    out.mkdir(parents=True)
    json_path = out / "android_boot_input_audit.json"
    md_path = out / "android_boot_input_audit.md"
    json_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    md_path.write_text(make_markdown(data), encoding="utf-8")

    print(f"wrote: {json_path}")
    print(f"wrote: {md_path}")
    print(f"device_target_level={data['device_target_level_candidates'] or 'UNKNOWN'}")
    print(f"framework_fcm_levels={data['framework_fcm_levels_found']}")
    print(f"vendor_global_fcm_comparison={data['global_fcm_comparison_status']}")
    print(f"vendor_unmapped_hal_groups={data['vendor_hals_missing_from_global_fcm_count']}")
    print(f"init_services={len(data['init_services'])}")
    print("READ-ONLY: input partitions were not modified; no proprietary binaries were copied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
