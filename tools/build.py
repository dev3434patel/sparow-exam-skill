#!/usr/bin/env python3
"""Write one ZIP per skill into downloads/, ready to upload in ChatGPT or Claude."""
import io
import pathlib
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def pack(folder):
    """The same files always give the same bytes."""
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        for file in sorted(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
            entry = zipfile.ZipInfo(file.relative_to(folder.parent).as_posix(), (2026, 1, 1, 0, 0, 0))
            entry.external_attr = 0o644 << 16
            archive.writestr(entry, file.read_bytes())
    return data.getvalue()


def main():
    target = ROOT / "downloads"
    target.mkdir(exist_ok=True)
    for folder in sorted((ROOT / "skills").iterdir()):
        (target / f"{folder.name}.zip").write_bytes(pack(folder))
    print(f"{len(list(target.glob('*.zip')))} files in {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
