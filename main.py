#!/usr/bin/env python3
"""Copy the bundled entry.png to the grader output directory.

Stdlib only. Tries /output/entry.png first, falls back to
output/entry.png relative to the current working directory.
"""
import hashlib
import shutil
import struct
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
MAX_DIMENSION = 1024


def validate_png(path):
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        raise SystemExit(f"entry.png is {len(data)} bytes, over the 1 MiB limit")
    if not data.startswith(PNG_SIGNATURE) or data[12:16] != b"IHDR":
        raise SystemExit("entry.png is not a valid PNG file")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise SystemExit(f"entry.png is {width}x{height}, over 1024x1024")
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        source = Path.cwd() / "entry.png"
    if not source.is_file():
        raise SystemExit("entry.png not found next to main.py or in cwd")
    width, height = validate_png(source)

    # Primary target is /output/entry.png; output/entry.png is the
    # fallback and is also written best-effort as a local mirror.
    src_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    written = []
    for target_dir in (Path("/output"), Path.cwd() / "output"):
        try:
            target_dir.mkdir(parents=True, exist_ok=True)
            destination = target_dir / "entry.png"
            shutil.copyfile(source, destination)
            dst_hash = hashlib.sha256(destination.read_bytes()).hexdigest()
            if src_hash != dst_hash:
                raise SystemExit("copied entry.png does not match the source")
            written.append(destination)
            print(
                f"wrote {destination} ({width}x{height}, "
                f"{destination.stat().st_size} bytes, sha256 {dst_hash})"
            )
        except OSError:
            continue
    if not written:
        raise SystemExit("could not write entry.png to any output directory")


if __name__ == "__main__":
    main()
