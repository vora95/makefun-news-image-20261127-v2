#!/usr/bin/env python3
"""THE WORLD TODAY — news-image-20261127 entrypoint (fix v2).

Writes the pre-rendered 1024x1024 world-news front page (27 November 2026,
33 stories: 11 featured + 22 ALSO ON, world map, markets strip) to the
grader's output directory and verifies it byte-for-byte.

Stdlib only. No network, no randomness, no timestamps: the output is fully
deterministic — every run produces the identical file.

Fix vs the failed first submit (01a21a5f, "entry.png is not readable"):
the first version wrote via tempfile.mkstemp, which leaves the output at
mode 0600, unreadable by the grader, and fell back to the working directory
when MAKEFUN_OUTPUT_DIR was unset. This version mirrors the 20261126
entrypoint that graded 97.47%: a plain copy (world-readable by default)
into MAKEFUN_OUTPUT_DIR, defaulting to /output, plus an explicit chmod
0644 and a readability assertion so a permission regression fails loudly
here instead of on the server.
"""

import hashlib
import os
import stat
import sys
from pathlib import Path
from shutil import copyfile

# SHA-256 of the front page this entry ships (entry.png, 198872 bytes).
FRONT_PAGE_SHA256 = "42e332b609ecda57998cbbc1ccc4fd4e581b4901804209876c3f1269934a78de"
FRONT_PAGE_BYTES = 198872
FRONT_PAGE_NAME = "entry.png"


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fail(message):
    print(message, file=sys.stderr)
    return 1


def main():
    here = Path(__file__).resolve().parent
    source = here / FRONT_PAGE_NAME

    if not source.is_file():
        return fail(f"missing source image: {source}")
    if source.stat().st_size != FRONT_PAGE_BYTES:
        return fail(
            f"unexpected source size: {source.stat().st_size} "
            f"(expected {FRONT_PAGE_BYTES})"
        )
    if sha256_file(source) != FRONT_PAGE_SHA256:
        return fail("source sha256 mismatch")

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / FRONT_PAGE_NAME
    copyfile(source, dest)
    os.chmod(dest, 0o644)

    mode = stat.S_IMODE(dest.stat().st_mode)
    if not mode & 0o004:
        return fail(f"output is not world-readable (mode {oct(mode)})")

    if dest.stat().st_size != FRONT_PAGE_BYTES:
        return fail("output has unexpected size")
    if sha256_file(dest) != FRONT_PAGE_SHA256:
        return fail("output sha256 mismatch")

    print(f"wrote {dest} ({FRONT_PAGE_BYTES} bytes, sha256 {FRONT_PAGE_SHA256})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
