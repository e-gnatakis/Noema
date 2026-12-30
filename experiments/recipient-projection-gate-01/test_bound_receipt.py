"""Archived review receipts retain the request and exact input bytes."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest

from test_projection_gate import fixture, enc, digest

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "bound_receipt.py"


class BoundReceiptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.old = fixture("review-1")
        self.new = fixture("review-2")

    def cli(self, op, case, *, reply=None, receipt=None, pin=None):
        contract, sha, projection = case
        p = self.root / "contract.json"
        p.write_bytes(contract)
        cmd = [sys.executable, "-B", str(SCRIPT), op, "--contract", str(p),
               "--expected-contract-sha256", sha if pin is None else pin]
        if receipt is not None:
            r = self.root / "receipt.json"
            r.write_bytes(receipt)
            cmd += ["--receipt", str(r)]
        return subprocess.run(cmd, input=enc(projection) if reply is None else reply,
                              capture_output=True, timeout=5)

    def accepted(self, process):
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(process.stderr, b"")
        return process.stdout

    def refused(self, process):
        self.assertEqual(process.returncode, 2, process.stderr)
        self.assertEqual(process.stdout, b"")
        self.assertNotIn(b"Traceback", process.stderr)

    def test_create_distinguishes_same_projection_for_two_requests(self):
        a = self.accepted(self.cli("create", self.old))
        b = self.accepted(self.cli("create", self.new))
        self.assertNotEqual(a, b)
        actual = json.loads(a)
        self.assertEqual(actual["request"], self.old[2]["request"])
        self.assertEqual(actual["reply_sha256"], digest(enc(self.old[2])))
        self.assertEqual(actual["gate_result"]["status"], "BOUND_MATCH")
        for field in ("authorization_established", "producer_authenticated", "truth_verified"):
            self.assertIs(actual["gate_result"][field], False)

    def test_fresh_process_verifies_only_current_receipt(self):
        old = self.accepted(self.cli("create", self.old))
        new = self.accepted(self.cli("create", self.new))
        self.assertEqual(self.accepted(self.cli("verify", self.new, receipt=new)), new)
        self.refused(self.cli("verify", self.new, receipt=old))
        self.refused(self.cli("verify", self.new, receipt=new, reply=enc(self.old[2])))
        self.refused(self.cli("create", self.new, pin=self.old[1]))

    def test_semantically_equal_reply_presentation_has_distinct_receipt(self):
        normal = self.accepted(self.cli("create", self.old))
        raw = json.dumps(self.old[2], indent=2).encode()
        other = self.accepted(self.cli("create", self.old, reply=raw))
        self.assertNotEqual(other, normal)
        self.refused(self.cli("verify", self.old, receipt=normal, reply=raw))
        self.assertEqual(self.accepted(self.cli("verify", self.old, receipt=other, reply=raw)), other)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires POSIX FIFO")
    def test_nonregular_leaf_refuses_without_blocking(self):
        contract, pin, reply = self.old
        cp = self.root / "valid-contract.json"
        cp.write_bytes(contract)
        rp = self.root / "valid-receipt.json"
        rp.write_bytes(self.accepted(self.cli("create", self.old)))
        fifo = self.root / "fifo"
        os.mkfifo(fifo)
        directory = self.root / "directory"
        directory.mkdir()
        contract_link = self.root / "contract-link"
        contract_link.symlink_to(cp)
        receipt_link = self.root / "receipt-link"
        receipt_link.symlink_to(rp)
        for flag, path in (("--contract", fifo), ("--receipt", fifo),
                           ("--contract", directory), ("--receipt", directory),
                           ("--contract", contract_link), ("--receipt", receipt_link)):
            with self.subTest(flag=flag, path=path.name):
                args = {"--contract": str(cp), "--expected-contract-sha256": pin,
                        "--receipt": str(rp)}
                args[flag] = str(path)
                command = [sys.executable, "-B", str(SCRIPT), "verify"]
                for key, value in args.items():
                    command += [key, value]
                self.refused(subprocess.run(command, input=enc(reply), capture_output=True,
                                            timeout=2))

    def test_changed_receipt_and_legacy_refused(self):
        old = self.accepted(self.cli("create", self.old))
        parsed = json.loads(old)
        parsed["gate_result"]["truth_verified"] = True
        for bad in (enc(parsed), old+b" ", b'{"a":1,"a":1}', b"x"*65537):
            with self.subTest(bad=bad[:40]):
                self.refused(self.cli("verify", self.old, receipt=bad))
        bare = enc(self.old[2]["projection"])
        self.refused(self.cli("create", self.old, reply=bare))
        self.refused(self.cli("verify", self.old, receipt=old, reply=bare))


if __name__ == "__main__":
    unittest.main()
