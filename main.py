#!/usr/bin/env python3
"""THE WORLD TODAY — news-image-20261127 entrypoint.

Writes the pre-rendered 1024x1024 world-news front page (27 November 2026,
33 stories: 11 featured + 22 ALSO ON, world map, markets strip) to the
grader's output directory and verifies it byte-for-byte.

Stdlib only. No network, no randomness, no timestamps: the output is fully
deterministic — every run produces the identical file. The copy is atomic
(temp file + rename) so a partial output can never be mistaken for the
front page.
"""

import hashlib
import os
import shutil
import sys
import tempfile

# SHA-256 of the front page this entry ships (entry.png, 198872 bytes).
FRONT_PAGE_SHA256 = "42e332b609ecda57998cbbc1ccc4fd4e581b4901804209876c3f1269934a78de"
FRONT_PAGE_BYTES = 198872

SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"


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
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.getcwd()
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, OUTPUT_NAME)

    if not os.path.isfile(source):
        return fail(f"missing source image: {source}")

    if os.path.getsize(source) != FRONT_PAGE_BYTES:
        return fail(
            f"unexpected source size: {os.path.getsize(source)} "
            f"(expected {FRONT_PAGE_BYTES})"
        )

    source_sha = sha256_file(source)
    if source_sha != FRONT_PAGE_SHA256:
        return fail(
            f"source sha256 mismatch: {source_sha} "
            f"(expected {FRONT_PAGE_SHA256})"
        )

    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".png")
    try:
        with os.fdopen(fd, "wb") as out_handle:
            with open(source, "rb") as in_handle:
                shutil.copyfileobj(in_handle, out_handle, length=1 << 20)
        if os.path.getsize(tmp_path) != FRONT_PAGE_BYTES:
            return fail("temporary copy has unexpected size")
        if sha256_file(tmp_path) != FRONT_PAGE_SHA256:
            return fail("temporary copy sha256 mismatch")
        os.replace(tmp_path, dest)
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

    dest_sha = sha256_file(dest)
    if dest_sha != FRONT_PAGE_SHA256 or os.path.getsize(dest) != FRONT_PAGE_BYTES:
        return fail(
            f"output verification failed: sha256 {dest_sha}, "
            f"size {os.path.getsize(dest)}"
        )

    print(f"wrote {dest} ({FRONT_PAGE_BYTES} bytes, sha256 {dest_sha})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
