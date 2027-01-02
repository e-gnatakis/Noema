"""Reproduce the exact licensed release from source or an extracted kit."""
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "tools/release.json"


def bundle(root=ROOT):
    data = (root / MANIFEST).read_bytes()
    release = json.loads(data)
    files = {MANIFEST: data}
    for path, digest in release["sha256"].items():
        target = root / path
        if not path.isascii() or not all(c.isalnum() or c in "._-/" for c in path) or ".." in path or Path(path).is_absolute():
            raise ValueError("Invalid manifest entry")
        if not target.is_file() or target.resolve() != target or not target.is_relative_to(root):
            raise ValueError(f"Unexpected release path {path}")
        content = target.read_bytes()
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError(f"Release content changed at {path}")
        files[path] = content
    files["README.md"] = files["tools/TOOLKIT.md"]
    files["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(files[path]).hexdigest()}  {path}\n" for path in sorted(files)
    ).encode()
    output = io.BytesIO()
    with ZipFile(output, "w") as archive:
        for path in sorted(files):
            info = ZipInfo("NOEMA/" + path)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, files[path], compress_type=ZIP_STORED)
    return output.getvalue()


if __name__ == "__main__":
    payload = bundle()
    version = json.loads((ROOT / MANIFEST).read_bytes())["version"]
    name = Path(f"NOEMA-Toolkit-{version}.zip")
    with name.open("xb") as stream:
        stream.write(payload)
    print(hashlib.sha256(payload).hexdigest(), name)
