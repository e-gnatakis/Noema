import hashlib
import json
import os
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


    @unittest.skipUnless(hasattr(os, "mkfifo") and hasattr(os, "O_NONBLOCK"),
                         "POSIX FIFO test")
    def test_swap_regular_to_fifo_before_open(self):
        # Hook both old Path.open and new os.open so this exact race
        # reproduces on the former implementation (bounded subprocess).
        script = """
import os, sys
from pathlib import Path
from unittest.mock import patch
import wire_cli
path = Path(sys.argv[1])
real_open, real_path_open = os.open, Path.open
swapped = False
def swap(candidate):
    global swapped
    if Path(candidate) == path and not swapped:
        swapped = True
        path.unlink()
        os.mkfifo(path)
def opening(candidate, *args, **kwargs):
    swap(candidate)
    return real_open(candidate, *args, **kwargs)
def path_open(candidate, *args, **kwargs):
    swap(candidate)
    return real_path_open(candidate, *args, **kwargs)
with patch.object(os, "open", opening), patch.object(Path, "open", path_open):
    try:
        wire_cli.main(["check", str(path)])
    except SystemExit as exc:
        assert swapped
        raise
raise AssertionError("replaced FIFO was not rejected")
"""
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "target.json"
            path.write_bytes(canonical(target()))
            result = subprocess.run([sys.executable, "-c", script, str(path)],
                                    cwd=HERE, capture_output=True, timeout=5)
            self.rejected(result)


    def test_replace_regular_with_another_regular_before_open(self):
        from unittest.mock import patch
        import wire_cli
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "target.json"
            replacement = path.with_name("replacement.json")
            path.write_bytes(canonical(target()))
            replacement.write_bytes(canonical(target("flow")))
            original_open = os.open
            def swap(candidate, flags):
                replacement.replace(path)
                return original_open(candidate, flags)
            with patch.object(os, "open", swap), self.assertRaises(ValueError):
                wire_cli.read_input(str(path), 1024 * 1024)


    def test_replace_regular_with_symlink_before_open(self):
        from unittest.mock import patch
        import wire_cli
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "target.json"
            target_path = path.with_name("other.json")
            path.write_bytes(canonical(target()))
            target_path.write_bytes(canonical(target("flow")))
            original_open = os.open
            def swap(candidate, flags):
                path.unlink()
                path.symlink_to(target_path)
                return original_open(candidate, flags)
            with patch.object(os, "open", swap), self.assertRaises((ValueError, OSError)):
                wire_cli.read_input(str(path), 1024 * 1024)


if __name__ == "__main__":
    unittest.main()
