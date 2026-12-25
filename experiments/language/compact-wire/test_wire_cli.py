import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from codec import BOOK_RAW, BOOK_SHA, canonical, TARGET

HERE = Path(__file__).resolve().parent


def run(method, raw=b"", *args):
    return subprocess.run([sys.executable, str(HERE / "wire_cli.py"), method, *args],
                          input=raw, capture_output=True, timeout=10)


def target(subject="humidity"):
    return {"profile": TARGET, "participants": ["observer-β"], "records": [
        {"type": "assertion", "act_id": None, "speaker": "observer-β",
         "author": "observer-β", "item": "v", "complete": True,
         "content": {"kind": "proposition", "predicate": "reduce",
                     "roles": {"theme": subject, "scope": "morning"}}}]}


class WireCLI(unittest.TestCase):
    def checked(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def rejected(self, result):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, b"")
        self.assertNotIn(b"Traceback", result.stderr)

    def test_pipe_single_and_batch(self):
        for data, flags in ((target(), ()), ([target(), target("flow")], ("--batch",))):
            source = json.dumps(data, ensure_ascii=False, indent=2).encode()
            wire = self.checked(run("encode", source, *flags))
            self.assertEqual(wire, self.checked(run("encode", canonical(data), *flags)))
            self.assertEqual(self.checked(run("decode", wire, *flags)), canonical(data))
            report = json.loads(self.checked(run("check", source, *flags)))
            self.assertEqual(report["source_input_bytes"], len(source))
            self.assertEqual(report["canonical_target_bytes"], len(canonical(data)))
            self.assertEqual(report["wire_bytes"], len(wire))
            self.assertEqual(report["wire_plus_codebook_bytes"], len(wire) + len(BOOK_RAW))
            self.assertEqual(report["wire_sha256"], hashlib.sha256(wire).hexdigest())
            self.assertEqual(report["codebook_sha256"], BOOK_SHA)
            self.assertTrue(report["exact_canonical_roundtrip"])

    def test_bad_json_and_unsupported_source(self):
        unsupported = target()
        unsupported["records"][0]["act_id"] = "bound-act"
        malformed = [b"", b"\xff", b'{"a":1,"a":2}', b'{"x":NaN}',
                     b"[" * 20000 + b"0" + b"]" * 20000, canonical(unsupported),
                     b" " * (1024 * 1024 + 1), canonical([target()])]
        for raw in malformed:
            with self.subTest(length=len(raw)):
                self.rejected(run("encode", raw))
                self.rejected(run("check", raw))

    def test_bad_wire_and_mode(self):
        wire = self.checked(run("encode", canonical(target())))
        data = json.loads(wire)
        data[1] = "0" * 64
        for raw in (wire+b"\n", canonical(data), b"[]", b" " * 65537):
            self.rejected(run("decode", raw))
        self.rejected(run("decode", wire, "--batch"))
        self.rejected(run("encode", b"[]", "--batch"))
        self.rejected(run("encode", canonical([target()] * 101), "--batch"))
        self.rejected(run("execute", b""))

    def test_regular_file_never_modified(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "target.json"
            original = canonical(target())
            path.write_bytes(original)
            self.checked(run("check", b"", str(path)))
            self.assertEqual(path.read_bytes(), original)
            link = path.with_name("link")
            link.symlink_to(path)
            self.rejected(run("encode", b"", str(link)))
            self.rejected(run("encode", b"", work))


if __name__ == "__main__":
    unittest.main()
