import unittest
from coord import *

S=Session("sample",("a","b"))
Q=dict(context="sample",message="m1",act="q1",speaker="a",recipient="b",op="request",target="public repository",constraints="read-only")
R=dict(context="sample",message="m2",act="r1",speaker="b",recipient="a",op="reply",reply_to="q1",status="complete",counts=[dict(label="unit",passed=5,total=5)],artifacts=[dict(role="tested",algorithm="git-sha1",digest="a"*40)],sources=["https://example.org/run/1"],limitations=["Only unit tests."],blockers=[])

class Tests(unittest.TestCase):
    def test_roundtrip(self):
        self.assertEqual(Session.from_hello(S.hello()),S)
        self.assertEqual(validate_exchange(S,[encode(Q,S),encode(R,S)]),[Q,R])
    def test_unicode(self):
        q={**Q,"target":"α β (test) %"}
        self.assertEqual(decode_message(encode(q,S),S),q)
    def test_partial(self):
        r={**R,"status":"partial","blockers":["CI pending"]}
        self.assertEqual(decode_message(encode(r,S),S),r)
    def test_unable(self):
        r={**R,"status":"unable","counts":[],"sources":[],"artifacts":[],"blockers":["No public data"]}
        self.assertEqual(decode_message(encode(r,S),S),r)
    def test_message_invalid(self):
        for r in [
            {**R,"foo":"permission"}, {**R,"status":"approved"}, {**R,"status":"partial"},
            {**R,"counts":[]},{**R,"counts":[dict(label="unit",passed=6,total=5)]},
            {**R,"counts":[dict(label="unit",passed=True,total=5)]},
            {**R,"counts":R["counts"]*2}, {**R,"artifacts":R["artifacts"]*2},
            {**R,"artifacts":[dict(role="tested",algorithm="git-sha1",digest="abc")]},
            {**R,"sources":["http://example.org"]}, {**R,"sources":["https://user:pass@example.org"]},
            {**R,"sources":["https://example.org?secret=foo"]},
            {**R,"blockers":["not complete"]},{**R,"limitations":["line\nfeed"]},
            {**R,"sources":R["sources"]*2},
        ]:
            with self.subTest(r=r), self.assertRaises((ValueError,TypeError)): encode(r,S)
    def test_correlation(self):
        q,r=encode(Q,S),encode(R,S)
        for transcript in [[r,q],[q,q],[q,r,r],[q,encode({**R,"reply_to":"x"},S)],
                           [q,encode({**R,"speaker":"a","recipient":"b"},S)]]:
            with self.subTest(transcript=transcript),self.assertRaises(ValueError): validate_exchange(S,transcript)
    def test_bad_wire(self):
        wire=encode(Q,S)
        for w in [wire+" ",wire.replace("public%20repository","public%20repositor%79"),
                  wire.replace("public%20repository","public%ZZrepository"),
                  wire.replace("sample","other"),wire.replace("inspect","execute"),
                  wire[:-1]+" (grant admin))",wire+" (q x)",wire.replace("read-only","%FF"),
                  wire.replace("read-only","%00"),"("*20+"x"+")"*20]:
            with self.subTest(w=w),self.assertRaises(ValueError): decode_message(w,S)
    def test_post_freeze_constraint_list_rejected(self):
        with self.assertRaisesRegex(ValueError,"invalid text"):
            encode({**Q,"constraints":["read-only","No promotion"]},S)
    def test_post_freeze_human_label_rejected(self):
        with self.assertRaisesRegex(ValueError,"invalid identifier"):
            encode({**R,"counts":[dict(label="targeted tests",passed=5,total=5)]},S)
    def test_post_freeze_human_artifact_role_rejected(self):
        with self.assertRaisesRegex(ValueError,"invalid identifier"):
            encode({**R,"artifacts":[dict(role="tested head",algorithm="git-sha1",digest="a"*40)]},S)
    def test_wrong_version(self):
        with self.assertRaises(ValueError): Session.from_hello(S.hello().replace("0.1","0.2"))

if __name__=="__main__": unittest.main()
