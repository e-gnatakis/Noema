import unittest
from coord_v03 import *

S=Session("sample",("a","b"))
Q=dict(context="sample",message="m1",act="q1",speaker="a",recipient="b",op="request",target="public repository",constraints=["read-only","No change"])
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
        for w in [wire+" ",wire.replace('"public repository"','"public\\u0020repository"'),
                  wire.replace("sample","other"),wire.replace("inspect","execute"),
                  wire[:-1]+" (grant admin))",wire+" (q x)",wire.replace("read-only",'"\\u0000"'),
                  wire.replace("read-only",'"unterminated'),"("*20+"x"+")"*20,
                  wire.replace("read-only",'"read-only"'),wire.replace("read-only","bad\\atom")]:
            with self.subTest(w=w),self.assertRaises(ValueError): decode_message(w,S)
    def test_text_quotes_parentheses_and_unicode(self):
        for text in [r'Ελληνικά (α β) "quote" \ slash %', '猫 🐈', 'single', '  a  ', 'a(b)c']:
            q={**Q,"target":text}
            w=encode(q,S)
            self.assertEqual(decode_message(w,S),q)
            self.assertEqual(encode(decode_message(w,S),S),w)
    def test_bad_urls(self):
        for u in ["https://example.org?","https://example.org#","https://example.org:","https://-bad.com",
                  "https://a..org","https://example.org.","https://example.org:444","https://example.org:0443",
                  "https://user@example.org","https://example.org/invalid%xx","https://999.999.999.999",
                  "https://example.org/\tbad","https://example.org\\bad","https://example.org:443?"]:
            with self.subTest(u=u),self.assertRaises(ValueError): encode({**R,"sources":[u]},S)
    def test_normalize_malformed_sessions_and_messages(self):
        for malformed in ["(hello NOEMA-COORD/0.3 sample (a b) c)","(hello NOEMA-COORD/0.3 sample a a)",
                          "(hello NOEMA-COORD/0.3 sample \"a\" b)"]:
            with self.subTest(malformed=malformed),self.assertRaises(ValueError): Session.from_hello(malformed)
        for malformed in [None,{}, {**Q,"context":[]},{**Q,"target":" "},{**R,"counts":None}]:
            with self.subTest(malformed=malformed),self.assertRaises(ValueError): encode(malformed,S)
    def test_preserve_constraint_order_and_text_labels(self):
        q={**Q,"constraints":["First constraint","Second constraint"]}
        r={**R,"counts":[dict(label="targeted tests",passed=5,total=5)],"artifacts":[dict(role="tested head",algorithm="git-sha1",digest="a"*40)]}
        self.assertEqual(validate_exchange(S,[encode(q,S),encode(r,S)]),[q,r])
    def test_reject_invalid_constraints(self):
        for c in ["read-only",[],["ok",""],["ok"]*17,["ok",{"grant":"admin"}]]:
            with self.subTest(c=c),self.assertRaises(ValueError): encode({**Q,"constraints":c},S)
    def test_wrong_version(self):
        with self.assertRaises(ValueError): Session.from_hello(S.hello().replace("0.3","0.2"))

if __name__=="__main__": unittest.main()
