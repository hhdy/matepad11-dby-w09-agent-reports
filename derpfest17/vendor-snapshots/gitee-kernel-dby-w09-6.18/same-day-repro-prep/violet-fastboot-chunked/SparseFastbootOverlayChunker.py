#!/usr/bin/env python3
"""Create independently flashable Android sparse overlays for ordinary Fastboot.

This tool does NOT run fastboot. It creates full-address-space sparse pieces whose
RAW/FILL extents are disjoint; all unowned blocks are DONT_CARE. Flash each piece
sequentially to the SAME partition using ordinary fastboot flash.

Supports Android sparse v1 (28-byte file header, 12-byte chunk headers), RAW,
FILL, DONT_CARE, and raw physical-partition backups. CRC32 and unknown chunks are
deliberately rejected. Source files are read-only; output is written to a new dir.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, List, Sequence

MAGIC = 0xED26FF3A
RAW = 0xCAC1
FILL = 0xCAC2
DONT_CARE = 0xCAC3
CRC32 = 0xCAC4
FILE_HEADER = struct.Struct("<IHHHHIIII")
CHUNK_HEADER = struct.Struct("<HHII")
HEADER_BYTES = 28
CHUNK_HEADER_BYTES = 12
COPY_BYTES = 4 * 1024 * 1024
RESERVED_BUDGET = 64 * 1024


@dataclass(frozen=True)
class SparseHeader:
    major: int
    minor: int
    file_header_size: int
    chunk_header_size: int
    block_size: int
    total_blocks: int
    total_chunks: int
    image_checksum: int

    @property
    def expanded_bytes(self) -> int:
        return self.block_size * self.total_blocks


@dataclass(frozen=True)
class Extent:
    start_block: int
    block_count: int
    kind: int
    data_offset: int | None = None
    fill_word: int | None = None

    def payload_bytes(self, block_size: int) -> int:
        if self.kind == RAW:
            return self.block_count * block_size
        if self.kind == FILL:
            return 4
        raise ValueError("DONT_CARE is not a payload extent")


@dataclass
class ParsedSparse:
    path: Path
    header: SparseHeader
    extents: List[Extent]
    file_bytes: int


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            data = f.read(COPY_BYTES)
            if not data:
                break
            digest.update(data)
    return digest.hexdigest()


def parse_sparse(path: Path) -> ParsedSparse:
    size = path.stat().st_size
    extents: List[Extent] = []
    with path.open("rb") as f:
        raw_header = f.read(HEADER_BYTES)
        if len(raw_header) != HEADER_BYTES:
            raise ValueError(f"Sparse header truncated: {path}")
        magic, major, minor, file_hdr, chunk_hdr, block_size, total_blocks, total_chunks, checksum = FILE_HEADER.unpack(raw_header)
        if magic != MAGIC:
            raise ValueError(f"Not Android sparse: {path}")
        if major != 1:
            raise ValueError(f"Unsupported sparse major version {major}")
        if file_hdr != HEADER_BYTES or chunk_hdr != CHUNK_HEADER_BYTES:
            raise ValueError(f"Unsupported header sizes file={file_hdr} chunk={chunk_hdr}; expected 28/12")
        if block_size <= 0 or block_size % 4 != 0:
            raise ValueError(f"Invalid sparse block size: {block_size}")
        if total_blocks == 0 or total_chunks == 0:
            raise ValueError("Empty sparse image is not accepted")
        if checksum != 0:
            raise ValueError("Nonzero sparse image checksum is unsupported by this splitter")

        header = SparseHeader(major, minor, file_hdr, chunk_hdr, block_size, total_blocks, total_chunks, checksum)
        logical_block = 0
        for index in range(total_chunks):
            chunk_raw = f.read(CHUNK_HEADER_BYTES)
            if len(chunk_raw) != CHUNK_HEADER_BYTES:
                raise ValueError(f"Chunk {index}: header truncated")
            kind, reserved, block_count, total_size = CHUNK_HEADER.unpack(chunk_raw)
            if reserved != 0:
                raise ValueError(f"Chunk {index}: nonzero reserved field")
            if total_size < CHUNK_HEADER_BYTES:
                raise ValueError(f"Chunk {index}: total_size smaller than header")
            payload_size = total_size - CHUNK_HEADER_BYTES
            chunk_start = logical_block

            if kind == RAW:
                expected = block_count * block_size
                if block_count == 0 or payload_size != expected:
                    raise ValueError(f"Chunk {index}: invalid RAW payload size")
                data_offset = f.tell()
                if data_offset + payload_size > size:
                    raise ValueError(f"Chunk {index}: RAW payload overruns file")
                extents.append(Extent(chunk_start, block_count, RAW, data_offset=data_offset))
                f.seek(payload_size, os.SEEK_CUR)
                logical_block += block_count
            elif kind == FILL:
                if block_count == 0 or payload_size != 4:
                    raise ValueError(f"Chunk {index}: invalid FILL chunk")
                fill_bytes = f.read(4)
                if len(fill_bytes) != 4:
                    raise ValueError(f"Chunk {index}: FILL word truncated")
                fill_word = struct.unpack("<I", fill_bytes)[0]
                extents.append(Extent(chunk_start, block_count, FILL, fill_word=fill_word))
                logical_block += block_count
            elif kind == DONT_CARE:
                if block_count == 0 or payload_size != 0:
                    raise ValueError(f"Chunk {index}: invalid DONT_CARE chunk")
                logical_block += block_count
            elif kind == CRC32:
                raise ValueError(f"Chunk {index}: CRC32 chunks are not supported; refusing lossy split")
            else:
                raise ValueError(f"Chunk {index}: unsupported sparse chunk type 0x{kind:04x}")

            if logical_block > total_blocks:
                raise ValueError(f"Chunk {index}: logical block count exceeds total_blocks")

        if logical_block != total_blocks:
            raise ValueError(f"Sparse blocks mismatch: parsed={logical_block} expected={total_blocks}")
        if f.tell() != size:
            raise ValueError(f"Sparse trailing bytes or unconsumed content: parsed={f.tell()} file={size}")

    return ParsedSparse(path, header, extents, size)


def split_raw_extent(extent: Extent, block_size: int, max_piece_bytes: int) -> List[Extent]:
    if extent.kind != RAW:
        return [extent]
    max_raw_bytes = max_piece_bytes - RESERVED_BUDGET
    max_blocks = max_raw_bytes // block_size
    if max_blocks < 1:
        raise ValueError("Piece limit is too small for one sparse block")
    result: List[Extent] = []
    consumed = 0
    while consumed < extent.block_count:
        count = min(max_blocks, extent.block_count - consumed)
        assert extent.data_offset is not None
        result.append(Extent(
            extent.start_block + consumed, count, RAW,
            data_offset=extent.data_offset + consumed * block_size,
        ))
        consumed += count
    return result


def estimate_piece_bytes(extents: Sequence[Extent], total_blocks: int, block_size: int) -> int:
    cursor = 0
    size = HEADER_BYTES
    for extent in extents:
        if extent.start_block < cursor:
            raise ValueError("Overlapping or out-of-order data extents")
        if extent.start_block > cursor:
            size += CHUNK_HEADER_BYTES
        size += CHUNK_HEADER_BYTES + extent.payload_bytes(block_size)
        cursor = extent.start_block + extent.block_count
    if cursor < total_blocks:
        size += CHUNK_HEADER_BYTES
    if not extents:
        raise ValueError("Cannot create an empty overlay piece")
    return size


def group_extents(extents: Sequence[Extent], header: SparseHeader, max_piece_bytes: int) -> List[List[Extent]]:
    groups: List[List[Extent]] = []
    current: List[Extent] = []
    for extent in extents:
        trial = current + [extent]
        if estimate_piece_bytes(trial, header.total_blocks, header.block_size) <= max_piece_bytes:
            current = trial
            continue
        if current:
            groups.append(current)
            current = [extent]
        else:
            current = [extent]
        one_size = estimate_piece_bytes(current, header.total_blocks, header.block_size)
        if one_size > max_piece_bytes:
            raise ValueError(f"Single extent cannot fit into requested piece limit: {one_size} > {max_piece_bytes}")
    if current:
        groups.append(current)
    return groups


def write_sparse_piece(source_path: Path, output_path: Path, header: SparseHeader, extents: Sequence[Extent]) -> None:
    chunks: List[tuple[int, int, Extent | None]] = []
    cursor = 0
    for extent in extents:
        if extent.start_block < cursor:
            raise ValueError("Overlapping extents while writing piece")
        if extent.start_block > cursor:
            chunks.append((DONT_CARE, extent.start_block - cursor, None))
        chunks.append((extent.kind, extent.block_count, extent))
        cursor = extent.start_block + extent.block_count
    if cursor < header.total_blocks:
        chunks.append((DONT_CARE, header.total_blocks - cursor, None))

    with output_path.open("xb") as out, source_path.open("rb") as source:
        out.write(FILE_HEADER.pack(
            MAGIC, header.major, header.minor, HEADER_BYTES, CHUNK_HEADER_BYTES,
            header.block_size, header.total_blocks, len(chunks), 0,
        ))
        for kind, blocks, extent in chunks:
            if kind == DONT_CARE:
                out.write(CHUNK_HEADER.pack(DONT_CARE, 0, blocks, CHUNK_HEADER_BYTES))
            elif kind == RAW:
                assert extent is not None and extent.data_offset is not None
                payload_size = blocks * header.block_size
                out.write(CHUNK_HEADER.pack(RAW, 0, blocks, CHUNK_HEADER_BYTES + payload_size))
                source.seek(extent.data_offset)
                remaining = payload_size
                while remaining:
                    data = source.read(min(COPY_BYTES, remaining))
                    if not data:
                        raise EOFError(f"Source RAW data truncated while writing {output_path.name}")
                    out.write(data)
                    remaining -= len(data)
            elif kind == FILL:
                assert extent is not None and extent.fill_word is not None
                out.write(CHUNK_HEADER.pack(FILL, 0, blocks, CHUNK_HEADER_BYTES + 4))
                out.write(struct.pack("<I", extent.fill_word))
            else:
                raise ValueError(f"Unexpected output kind 0x{kind:04x}")
        out.flush()
        os.fsync(out.fileno())


def extents_for_raw_file(path: Path, block_size: int, max_piece_bytes: int) -> tuple[SparseHeader, List[Extent]]:
    size = path.stat().st_size
    if size == 0 or size % block_size:
        raise ValueError(f"Raw backup length must be a nonzero multiple of {block_size}: {size}")
    total_blocks = size // block_size
    header = SparseHeader(1, 0, HEADER_BYTES, CHUNK_HEADER_BYTES, block_size, total_blocks, 1, 0)
    max_raw_bytes = max_piece_bytes - RESERVED_BUDGET
    max_blocks = max_raw_bytes // block_size
    if max_blocks < 1:
        raise ValueError("Piece limit is too small")
    extents: List[Extent] = []
    offset_blocks = 0
    while offset_blocks < total_blocks:
        count = min(max_blocks, total_blocks - offset_blocks)
        extents.append(Extent(offset_blocks, count, RAW, data_offset=offset_blocks * block_size))
        offset_blocks += count
    return header, extents


def compare_overlays(source_path: Path, source_extents: Sequence[Extent], pieces: Sequence[Path], block_size: int) -> tuple[int, int]:
    """Prove that piece RAW/FILL extents exactly reproduce source RAW/FILL extents."""
    source_records = sorted(source_extents, key=lambda e: e.start_block)
    piece_records: List[tuple[Extent, Path]] = []
    for piece_path in pieces:
        parsed = parse_sparse(piece_path)
        if parsed.header.block_size != block_size:
            raise ValueError(f"Piece block size mismatch: {piece_path}")
        piece_records.extend((extent, piece_path) for extent in parsed.extents)
    piece_records.sort(key=lambda pair: pair[0].start_block)

    si = pi = 0
    src_used = pi_used = 0
    compared_raw_bytes = 0
    compared_fill_bytes = 0
    with source_path.open("rb") as sf:
        piece_handles: dict[Path, BinaryIO] = {}
        try:
            while si < len(source_records) and pi < len(piece_records):
                se = source_records[si]
                pe, ppath = piece_records[pi]
                s_remaining = se.block_count - src_used
                p_remaining = pe.block_count - pi_used
                s_pos = se.start_block + src_used
                p_pos = pe.start_block + pi_used
                if s_pos != p_pos:
                    raise ValueError(f"Overlay block coverage mismatch: source={s_pos}, pieces={p_pos}")
                take_blocks = min(s_remaining, p_remaining)
                if se.kind != pe.kind:
                    raise ValueError(f"Overlay chunk type mismatch at block {s_pos}")
                if se.kind == FILL:
                    if se.fill_word != pe.fill_word:
                        raise ValueError(f"Overlay FILL mismatch at block {s_pos}")
                    compared_fill_bytes += take_blocks * block_size
                elif se.kind == RAW:
                    assert se.data_offset is not None and pe.data_offset is not None
                    handle = piece_handles.get(ppath)
                    if handle is None:
                        handle = ppath.open("rb")
                        piece_handles[ppath] = handle
                    s_off = se.data_offset + src_used * block_size
                    p_off = pe.data_offset + pi_used * block_size
                    remaining = take_blocks * block_size
                    while remaining:
                        count = min(COPY_BYTES, remaining)
                        sf.seek(s_off)
                        handle.seek(p_off)
                        sb = sf.read(count)
                        pb = handle.read(count)
                        if len(sb) != count or len(pb) != count or sb != pb:
                            raise ValueError(f"Overlay RAW byte mismatch at logical byte {s_pos * block_size}")
                        s_off += count
                        p_off += count
                        remaining -= count
                    compared_raw_bytes += take_blocks * block_size
                else:
                    raise ValueError("Unexpected extent type during overlay verification")

                src_used += take_blocks
                pi_used += take_blocks
                if src_used == se.block_count:
                    si += 1
                    src_used = 0
                if pi_used == pe.block_count:
                    pi += 1
                    pi_used = 0

            if si != len(source_records) or pi != len(piece_records):
                raise ValueError("Overlay has missing or extra RAW/FILL data extents")
        finally:
            for handle in piece_handles.values():
                handle.close()
    return compared_raw_bytes, compared_fill_bytes


def create_output_dir(path: Path) -> None:
    if path.exists():
        if not path.is_dir():
            raise ValueError(f"Output path exists and is not a directory: {path}")
        if any(path.iterdir()):
            raise ValueError(f"Output directory must be new or empty: {path}")
    else:
        path.mkdir(parents=True)


def build(input_path: Path, output_dir: Path, max_piece_mib: int, expected_size: int | None,
          expected_sha256: str | None, mode: str, block_size: int) -> dict:
    if not input_path.is_file():
        raise FileNotFoundError(input_path)
    actual_size = input_path.stat().st_size
    actual_sha = sha256_file(input_path)
    if expected_size is not None and actual_size != expected_size:
        raise ValueError(f"Input size mismatch: expected={expected_size} actual={actual_size}")
    if expected_sha256 and actual_sha.lower() != expected_sha256.lower():
        raise ValueError(f"Input SHA256 mismatch: expected={expected_sha256} actual={actual_sha}")

    max_piece_bytes = max_piece_mib * 1024 * 1024
    if max_piece_mib < 8:
        raise ValueError("Use at least 8 MiB per piece")

    with input_path.open("rb") as f:
        first4 = f.read(4)
    detected = "sparse" if len(first4) == 4 and struct.unpack("<I", first4)[0] == MAGIC else "raw"
    actual_mode = detected if mode == "auto" else mode
    if actual_mode != detected:
        raise ValueError(f"Selected mode {actual_mode} does not match detected input mode {detected}")

    if actual_mode == "sparse":
        parsed = parse_sparse(input_path)
        header = parsed.header
        extents: List[Extent] = []
        for extent in parsed.extents:
            extents.extend(split_raw_extent(extent, header.block_size, max_piece_bytes))
        source_extents = parsed.extents
    else:
        header, extents = extents_for_raw_file(input_path, block_size, max_piece_bytes)
        source_extents = [Extent(0, header.total_blocks, RAW, data_offset=0)]

    groups = group_extents(extents, header, max_piece_bytes)
    create_output_dir(output_dir)
    pieces: List[Path] = []
    piece_rows = []
    for index, group in enumerate(groups, 1):
        name = f"{input_path.stem}.piece{index:03d}.sparse.img"
        output_path = output_dir / name
        write_sparse_piece(input_path, output_path, header, group)
        out_size = output_path.stat().st_size
        if out_size > max_piece_bytes:
            raise ValueError(f"Output piece exceeds limit: {name} {out_size} > {max_piece_bytes}")
        out_sha = sha256_file(output_path)
        pieces.append(output_path)
        piece_rows.append({
            "file": name,
            "bytes": out_size,
            "sha256": out_sha,
            "data_extents": len(group),
            "first_data_block": group[0].start_block,
            "last_data_block_exclusive": group[-1].start_block + group[-1].block_count,
        })

    raw_bytes, fill_expanded_bytes = compare_overlays(input_path, source_extents, pieces, header.block_size)
    manifest = {
        "format": "android-sparse-overlay-pieces",
        "input": str(input_path),
        "input_mode": actual_mode,
        "input_bytes": actual_size,
        "input_sha256": actual_sha,
        "block_size": header.block_size,
        "total_blocks": header.total_blocks,
        "expanded_bytes": header.expanded_bytes,
        "piece_limit_bytes": max_piece_bytes,
        "piece_count": len(pieces),
        "raw_payload_bytes_verified": raw_bytes,
        "fill_expanded_bytes_verified": fill_expanded_bytes,
        "overlay_equivalence": "PASS",
        "pieces": piece_rows,
        "flash_note": "Flash each piece sequentially to the SAME partition using ordinary fastboot flash. DONT_CARE extents preserve blocks written by other pieces.",
    }
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--max-piece-mib", type=int, default=240)
    parser.add_argument("--expected-size", type=int)
    parser.add_argument("--expected-sha256")
    parser.add_argument("--mode", choices=("auto", "sparse", "raw"), default="auto")
    parser.add_argument("--block-size", type=int, default=4096, help="Raw backup block size (default 4096)")
    args = parser.parse_args()

    try:
        manifest = build(
            args.input.resolve(), args.output_dir.resolve(), args.max_piece_mib,
            args.expected_size, args.expected_sha256, args.mode, args.block_size,
        )
    except Exception as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    print("CHUNK_BUILD=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
