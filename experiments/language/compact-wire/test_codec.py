import copy,json,unittest
from codec import *
from measure import cases,target
class Tests(unittest.TestCase):
 def setUp(self):self.x=target(next(cases())[1])
 def test_all_roundtrips(self):
  x=[target(r) for _,r in cases()]
  for a in x:self.assertEqual(decode(encode(a)),a)
  self.assertEqual(decode_batch(encode_batch(x)),x)
 def test_tamper(self):
  v=json.loads(encode(self.x))
  wrong=copy.deepcopy(v);wrong[3][0][-1]=["r","a","b","c"]
  for variant in ([True,*v[1:]],[v[0],"0"*64,*v[2:]],wrong):
   with self.assertRaises((ValueError,TypeError)):decode(canonical(variant))
  with self.assertRaises(ValueError):decode(encode(self.x)+b" ")
 def test_unsupported(self):
  x=copy.deepcopy(self.x);x["records"][0]["act_id"]="not-null"
  with self.assertRaises(ValueError):encode(x)
 def test_nested_invalid(self):
  v=json.loads(encode(self.x));v[3][0][-1]=["r",["k","bad"]]
  with self.assertRaises(ValueError):decode(canonical(v))
 def test_batch_pin_and_limits(self):
  b=json.loads(encode_batch([self.x]));b[1]="0"*64
  with self.assertRaises(ValueError):decode_batch(canonical(b))
  with self.assertRaises(ValueError):encode_batch([])
 def test_optional_presence(self):
  x=copy.deepcopy(self.x);x["records"][0]["complete"]=True
  self.assertNotEqual(encode(self.x),encode(x));self.assertEqual(decode(encode(x)),x)
