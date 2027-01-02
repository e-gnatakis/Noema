"""Emit a single offline HTML file from the five pinned decoder cores."""
import hashlib
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def build():
    pins = json.loads((ROOT / "tools/release.json").read_bytes())["sha256"]
    blocks = []
    for name in sorted(pins):
        if not name.endswith("_decoder.mjs"):
            continue
        data = (ROOT / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != pins[name]:
            raise ValueError(name)
        core, marker, _ = data.decode().partition("export const decodeTranscript=")
        if not marker:
            raise ValueError("Review updated decoder")
        core = "\n".join(line.removeprefix("export ") for line in core.splitlines()
                         if not line.startswith("import "))
        core = core.replace('Buffer.byteLength(scalars(raw),"utf8")',
                            'new TextEncoder().encode(scalars(raw)).length')
        if "Buffer." in core or "</script" in core.lower():
            raise ValueError("Unexpected decoder dependency")
        blocks.append("(()=>{\n" + core + "\nregistry.set(PROFILE,decodeAndInspect);})();")
    if len(blocks) != 5:
        raise ValueError("Incomplete profile set")
    template = (HERE / "interface.html").read_text(encoding="utf-8")
    terms = html.escape((ROOT / "LICENSES/Apache-2.0.txt").read_text(encoding="utf-8"))
    return template.replace("/*DECODERS*/", "\n".join(blocks)).replace("<!--TERMS-->", terms)


if __name__ == "__main__":
    Path("NOEMA-Lab.html").write_bytes(build().encode())
