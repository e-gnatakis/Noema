import unittest
from recovery_compare import native
from discourse import decode_transcript
class CompareTests(unittest.TestCase):
 def test_equal_record(self):
  sx="(scope s1 b group G)"
  self.assertEqual(native('["scope","s1","b","group","G"]',"json"),sx)
  self.assertEqual(native("Scope s1 by b: group G","english"),sx)
 def test_numeric_type(self):
  with self.assertRaises(ValueError):native('["claim","c","b","A","alleged","s","certain",["count","m","5",5,"units"],["evidence","e"]]',"json")
 def test_polarity_preserved(self):
  self.assertIn("deny",native("Claim c by b attributed A reported in s certain: fact analyzed raw deny; evidence e","english"))
