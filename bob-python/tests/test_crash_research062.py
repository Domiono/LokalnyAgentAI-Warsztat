import unittest
from unittest.mock import patch
import crash_research062 as c
class CrashResearch(unittest.TestCase):
 def test_scope_and_queries(self):
  a=dict(kind="project_read",scope="crashcompare062",project="example",crash_categories062=[1,2,5])
  self.assertEqual(c.plan(a,"example"),[1,2,5]);self.assertIsNone(c.plan(a,"other"))
  bad={**a,"crash_categories062":["private"]};self.assertIsNone(c.plan(bad,"example"))
  calls=[]
  def run(q,*args,**kwargs):
   calls.append(q);u="https://example.org/a" if len(calls)==1 else "https://example.org/b"
   text="The SIGSEGV marker signals a native crash in this synthetic diagnostic example." if len(calls)==1 else "VK_ERROR_DEVICE_LOST is an example of a graphics device loss marker."
   return "",[u],[dict(kind="web",url=u,excerpts=[text],citation_indexes=[0])]
  with patch("research.run",side_effect=run):s,e=c.run([1,2,5])
  self.assertEqual(calls,list(c.QUERIES[1:3]));self.assertIn("Pozostałe rodzaje markerów: 1",s);self.assertEqual(e["sources"],["https://example.org/a","https://example.org/b"])
 def test_no_evidence(self):
  with patch("research.run",return_value=("",[],[])):s,e=c.run([1])
  self.assertIsNone(e);self.assertIn("Nie znalazłem",s)
