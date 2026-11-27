"""Entry program for make.fun: Meme Sprint 3: AI Agent Goes Rogue."""

import os
import struct
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_DIM = 1024


def _inspect_image_dimensions(data: bytes) -> tuple[int, int]:
    """Read pixel width/height from PNG or JPEG bytes using stdlib only."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 4 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            if i + 4 > len(data):
                break
            seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2) and i + 9 <= len(data):
                h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                return w, h
            i += 2 + seg_len
    raise ValueError("Unsupported or corrupt image (expected PNG or JPEG)")


def main() -> None:
    bot_dir = Path(os.environ.get("MAKEFUN_BOT_DIR") or Path(__file__).resolve().parent)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    src = bot_dir / "meme.png"
    data = src.read_bytes()
    if not (1 <= len(data) <= MAX_BYTES):
        raise ValueError(f"Image size out of bounds: {len(data)} bytes")
    w, h = _inspect_image_dimensions(data)
    if w > MAX_DIM or h > MAX_DIM or w <= 0 or h <= 0:
        raise ValueError(f"Image dimensions out of bounds: {w}x{h}")
    (out_dir / "entry.png").write_bytes(data)


if __name__ == "__main__":
    main()
