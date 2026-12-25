import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from coord_v03 import Session, encode
from coord_cli import decode, MAX_TRANSCRIPT_BYTES

HERE = Path(__file__).resolve().parent


def run(method, raw=b"", *args):
    return subprocess.run([sys.executable, str(HERE/"coord_cli.py"), method, *args],
                          input=raw, capture_output=True, timeout=5)


def sample():
    s=Session("sample",("sender","reviewer"))
    messages=[]
    for i,status in enumerate(("complete","partial","unable"),1):
        q=dict(context=s.context,message=f"m{2*i-1}",act=f"q{i}",speaker="sender",recipient="reviewer",op="request",target=f"fixture-{i}",constraints=["Read only"])
        r=dict(context=s.context,message=f"m{2*i}",act=f"r{i}",speaker="reviewer",recipient="sender",op="reply",reply_to=q["act"],status=status,counts=[dict(label="rows",passed=1,total=2)] if status!="unable" else [],artifacts=[],sources=["https://example.org/fixture"] if status=="complete" else [],limitations=["Όχι συμπέρασμα"],blockers=[] if status=="complete" else ["Incomplete fixture"])
        messages.extend([q,r])
    frames=[s.hello(),*[encode(m,s) for m in messages]]
    return s,messages,frames


class CoordCLI(unittest.TestCase):
    def checked(self,r):
        self.assertEqual(r.returncode,0,r.stderr)
        return json.loads(r.stdout)

    def rejected(self,r):
        self.assertEqual(r.returncode,2,r.stderr)
        self.assertEqual(r.stdout,b"")
        self.assertNotIn(b"Traceback",r.stderr)

    def test_complete_partial_unable(self):
        _,messages,frames=sample()
        raw="\n".join(frames).encode()
        check=self.checked(run("check",raw,"--require-replies"))
        self.assertEqual(check["input_sha256"],hashlib.sha256(raw).hexdigest())
        self.assertEqual(check["reply_statuses"],{"q1":"complete","q2":"partial","q3":"unable"})
        self.assertTrue(check["all_requests_replied"])
        self.assertFalse(check["truth_established"])
        self.assertFalse(check["producer_authenticated"])
        self.assertFalse(check["authorization_granted"])
        self.assertNotIn("messages",check)
        decoded=self.checked(run("decode-exchange",raw+b"\n"))
        self.assertEqual(decoded["messages"],messages)
        self.assertEqual(decoded["input_bytes"],len(raw)+1)

    def test_pending_and_correlation(self):
        s,m,frames=sample()
        raw="\n".join(frames[:2]).encode()
        self.assertEqual(self.checked(run("check",raw))["pending_request_acts"],["q1"])
        self.rejected(run("check",raw,"--require-replies"))
        for seq in ([frames[0],frames[2]], [*frames[:3],frames[2]], [frames[0],frames[1],frames[4]], [frames[0],frames[1],encode(dict(m[1],reply_to="wrong"),s)]):
            self.rejected(run("decode-exchange","\n".join(seq).encode()))

    def test_malformed_and_bounds(self):
        _,_,frames=sample()
        raw="\n".join(frames).encode()
        for bad in (b"", b"\xff",raw+b"\n\n",raw.replace(b"\n",b"\r\n"),raw.replace(b"(hello ",b"(hello  "),raw.replace(b"NOEMA-COORD/0.3",b"NOEMA-COORD/0.4"),b" "*(MAX_TRANSCRIPT_BYTES+1),b"\n".join([frames[0].encode()]+[b"()" for _ in range(129)])):
            self.rejected(run("check",bad))
        self.rejected(run("execute",raw))

    def test_regular_path_unchanged(self):
        _,_,frames=sample()
        raw="\n".join(frames).encode()
        with tempfile.TemporaryDirectory() as work:
            f=Path(work)/"wire";f.write_bytes(raw)
            self.checked(run("check",b"",str(f)))
            self.assertEqual(f.read_bytes(),raw)
            link=f.with_name("link");link.symlink_to(f)
            self.rejected(run("check",b"",str(link)))
            if hasattr(os,"mkfifo"):
                fifo=f.with_name("fifo");os.mkfifo(fifo)
                self.rejected(run("check",b"",str(fifo)))

    @unittest.skipUnless(hasattr(os,"mkfifo") and hasattr(os,"O_NONBLOCK"),"POSIX FIFO")
    def test_swap_to_fifo_no_hang(self):
        script="""
import os,sys
from pathlib import Path
from unittest.mock import patch
import coord_cli
target=Path(sys.argv[1]);original=os.open
def swap(path,flags):
    target.unlink()
    os.mkfifo(target)
    return original(path,flags)
with patch.object(os,"open",swap):
    raise SystemExit(coord_cli.main(["check",str(target)]))
"""
        with tempfile.TemporaryDirectory() as work:
            f=Path(work)/"wire";f.write_bytes(b"test")
            r=subprocess.run([sys.executable,"-c",script,str(f)],cwd=HERE,capture_output=True,timeout=5)
            self.rejected(r)
