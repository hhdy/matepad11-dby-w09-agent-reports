import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import SparseFastbootOverlayChunker as c


def write_fixture(path: Path, block_size: int, total_blocks: int, chunks):
    with path.open("wb") as f:
        f.write(c.FILE_HEADER.pack(c.MAGIC, 1, 0, 28, 12, block_size, total_blocks, len(chunks), 0))
        for kind, blocks, payload in chunks:
            if kind == c.RAW:
                f.write(c.CHUNK_HEADER.pack(kind, 0, blocks, 12 + len(payload)))
                f.write(payload)
            elif kind == c.FILL:
                f.write(c.CHUNK_HEADER.pack(kind, 0, blocks, 16))
                f.write(struct.pack("<I", payload))
            elif kind == c.DONT_CARE:
                f.write(c.CHUNK_HEADER.pack(kind, 0, blocks, 12))


with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    block_size = 4096
    raw_a = bytes((i * 17) % 256 for i in range(900 * block_size))
    raw_b = bytes((i * 29 + 3) % 256 for i in range(900 * block_size))
    raw_c = bytes((i * 41 + 7) % 256 for i in range(900 * block_size))
    chunks = [
        (c.FILL, 2, 0x616C4467),
        (c.RAW, 900, raw_a),
        (c.DONT_CARE, 10, None),
        (c.RAW, 900, raw_b),
        (c.FILL, 5, 0xAABBCCDD),
        (c.DONT_CARE, 3, None),
        (c.RAW, 900, raw_c),
        (c.DONT_CARE, 330, None),
    ]
    sparse_source = root / "fixture.sparse.img"
    write_fixture(sparse_source, block_size, 3050, chunks)

    sparse_out = root / "sparse-pieces"
    sparse_manifest = c.build(sparse_source, sparse_out, 8, None, None, "auto", block_size)
    assert sparse_manifest["overlay_equivalence"] == "PASS"
    assert sparse_manifest["piece_count"] >= 2
    assert all(piece["bytes"] <= 8 * 1024 * 1024 for piece in sparse_manifest["pieces"])

    expected = bytearray(3050 * block_size)
    parsed = c.parse_sparse(sparse_source)
    for extent in parsed.extents:
        lo = extent.start_block * block_size
        hi = lo + extent.block_count * block_size
        if extent.kind == c.RAW:
            with sparse_source.open("rb") as f:
                f.seek(extent.data_offset)
                expected[lo:hi] = f.read(hi - lo)
        else:
            pattern = struct.pack("<I", extent.fill_word)
            expected[lo:hi] = pattern * ((hi - lo) // 4)

    actual = bytearray(3050 * block_size)
    for piece_path in sorted(sparse_out.glob("*.img")):
        piece = c.parse_sparse(piece_path)
        for extent in piece.extents:
            lo = extent.start_block * block_size
            hi = lo + extent.block_count * block_size
            if extent.kind == c.RAW:
                with piece_path.open("rb") as f:
                    f.seek(extent.data_offset)
                    actual[lo:hi] = f.read(hi - lo)
            else:
                pattern = struct.pack("<I", extent.fill_word)
                actual[lo:hi] = pattern * ((hi - lo) // 4)
    assert actual == expected

    raw_backup = root / "physical-super-backup.raw"
    raw_backup.write_bytes(bytes((i * 11 + 5) % 256 for i in range(2400 * block_size)))
    raw_out = root / "raw-rollback-pieces"
    raw_manifest = c.build(raw_backup, raw_out, 8, None, None, "auto", block_size)
    assert raw_manifest["input_mode"] == "raw"
    assert raw_manifest["overlay_equivalence"] == "PASS"
    assert raw_manifest["piece_count"] >= 2
    assert all(piece["bytes"] <= 8 * 1024 * 1024 for piece in raw_manifest["pieces"])

print("SYNTHETIC_SPARSE_OVERLAY_TEST=PASS")
