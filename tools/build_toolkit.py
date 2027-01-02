"""Build the portable toolkit from an explicit set of public files."""
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

import noema


def build():
    root = noema.ROOT
    _, fixtures = noema.gate.fixture_set(root)
    paths = set(fixtures)
    paths.update("tools/" + name for name in (
        "TOOLKIT.md", "noema.py", "example.noema", "test_toolkit.py", "build_toolkit.py",
        "local_acceptance.py", "local_acceptance_node.mjs", "local-acceptance-plan.json"))
    paths.update("experiments/" + name for name in (
        "coordination-03/coord_v03.py", "discourse-01/receipt_consumer.mjs",
        "row-schema-01/row_schema.py", "cnf-report-contract-01/report_contract.py",
        "parallel-append-01/parallel_append.py", "parallel-append-01/parallel_append.mjs",
        "dependency-guard-01/guard.py", "dependency-guard-01/guard_projection.py"))
    for i, stem in enumerate(noema.STEMS, 1):
        base = f"experiments/discourse-0{i}/{stem}"
        paths.add(base + ("_discourse.py" if i > 1 else ".py"))
        paths.add(base + "_decoder.mjs")
    files = {path: (root / path).read_bytes() for path in sorted(paths)}
    files["README.md"] = files["tools/TOOLKIT.md"]
    files["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {path}\n" for path, data in files.items()
    ).encode()
    output = Path(f"NOEMA-Toolkit-{noema.VERSION}.zip")
    with ZipFile(output, "x") as archive:
        for path, data in files.items():
            archive.writestr(ZipInfo("NOEMA/" + path), data, compress_type=ZIP_DEFLATED)
    print(output, hashlib.sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    build()
