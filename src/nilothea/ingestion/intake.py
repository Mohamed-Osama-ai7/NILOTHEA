"""Look at a file from outside before anyone uses it: python -m nilothea.ingestion.intake FILE [FILE ...]

Reads only. It never opens, converts, moves or approves the file. A clean report means "a person may now
check rights and content", not "safe": there is no virus scan here.
"""

import hashlib
import json
import struct
import sys
from pathlib import Path

MB = 1024 * 1024
# suffix: (first bytes, size limit)
ALLOWED = {
    ".glb": (b"glTF", 100 * MB),
    ".pdf": (b"%PDF-", 50 * MB),
    ".png": (b"\x89PNG\r\n\x1a\n", 25 * MB),
    ".jpg": (b"\xff\xd8\xff", 25 * MB),
    ".jpeg": (b"\xff\xd8\xff", 25 * MB),
}
ACTIVE_PDF = (b"/JavaScript", b"/JS", b"/Launch", b"/EmbeddedFile", b"/OpenAction")


def _glb_problems(content: bytes) -> list[str]:
    """A 3D file must be complete in itself: a link inside it would make a visitor's browser fetch it."""
    try:
        _, version, length = struct.unpack_from("<4sII", content)
        size, kind = struct.unpack_from("<I4s", content, 12)
        scene = json.loads(content[20 : 20 + size])
    except (struct.error, ValueError):
        return ["the 3D file is damaged"]
    if version != 2 or length != len(content) or kind != b"JSON" or not isinstance(scene, dict):
        return ["the 3D file is damaged or not glTF 2"]
    links = [
        item["uri"] for part in ("buffers", "images") for item in scene.get(part, [])
        if isinstance(item, dict) and not str(item.get("uri", "data:")).startswith("data:")
    ]
    return [f"the 3D file links to {link[:80]!r}" for link in links]


def inspect(path: Path) -> dict:
    suffix = path.suffix.lower()
    size = path.stat().st_size
    report = {"file": path.name, "bytes": size, "sha256": None, "problems": []}
    if suffix not in ALLOWED:
        report["problems"].append(f"{suffix or 'no suffix'} is not an accepted type")
        return report
    start, limit = ALLOWED[suffix]
    if size > limit:
        report["problems"].append(f"larger than {limit // MB} MB")
        return report
    content = path.read_bytes()
    report["sha256"] = hashlib.sha256(content).hexdigest()
    if not content.startswith(start):
        report["problems"].append(f"the content is not {suffix}")
    elif suffix == ".glb":
        report["problems"] += _glb_problems(content)
    elif suffix == ".pdf":
        report["problems"] += [f"active content {m.decode()}" for m in ACTIVE_PDF if m in content]
    return report


def main() -> int:
    reports = [inspect(Path(a)) for a in sys.argv[1:]]
    print(json.dumps(reports, indent=2, ensure_ascii=False))
    return int(not reports or any(r["problems"] for r in reports))


if __name__ == "__main__":
    raise SystemExit(main())
