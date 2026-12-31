import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from test_goal_flow068 import NoModel
import source_rejection069 as s,source_rejection_fixture069 as f
class SourceRejection(unittest.TestCase):
 def test_actual_scope_restart_filter_and_clear(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);m=Memory(str(root/'memory.sqlite'));state=State(Workspace(root),m,NoModel())
   try:
    f.CALLS.clear()
    with patch('web_search.search',side_effect=f.search),patch('public_web.read_url',side_effect=f.read):
     def send(q):return state.action('chat_send',{'text':q})['answer']
     a=send(f.SEARCH);self.assertIn(f.URLS[0],a);self.assertIn(f.URLS[1],a)
     n=len(f.CALLS);self.assertIn("Zapamiętałem odrzucenie",send(f.REJECT));self.assertEqual(n,len(f.CALLS))
     saved=s.stored(state.chat);rows=list(json.loads(saved).values());self.assertEqual(rows[0][1],f.URLS[0]);self.assertNotIn(f.Q,saved);self.assertNotIn("obsluguje format",saved)
     a=send(f.REPEAT);self.assertIn("1 zapisanych adresów",a);self.assertIn(f.URLS[1],a);self.assertNotIn(f.URLS[0],a);self.assertEqual(f.CALLS[n:],[('search',f.Q),('read',f.URLS[1])])
     m.db.close();m=Memory(str(root/'memory.sqlite'));state=State(Workspace(root),m,NoModel())
     n=len(f.CALLS);self.assertIn(s.MISSING,send(f.OTHER_REPEAT));self.assertEqual(n,len(f.CALLS))
     a=send(f.EXPLICIT);self.assertIn(f.URLS[1],a);self.assertNotIn(f.URLS[0],a)
     self.assertIn("Usunąłem odrzucenia",send(f.CLEAR));self.assertEqual(json.loads(s.stored(state.chat)),{})
     n=len(f.CALLS);self.assertIn(s.MISSING,send(f.EXPLICIT));self.assertEqual(n,len(f.CALLS))
     a=send(f.SEARCH);self.assertIn(f.URLS[0],a);self.assertIn(f.URLS[1],a)
   finally:m.db.close()
 def test_bad_scope_and_expiry(self):
  self.assertIsNone(s.context({'kind':'research','research_query':f.Q,'research_site':'example.com'}))
  self.assertIsNone(s.context({'kind':'research','research_query':f.Q,'research_direct':True}))
  self.assertIsNone(s.request('Odrzuc zrodlo S1 dla tego pytania i wyslij'))
  self.assertNotEqual(s.topic(f.Q),s.topic(f.OTHER))
  self.assertNotEqual(s.topic(f.Q),s.topic(f.Q+' nie'))
  stamp=1000000000;row=[s.topic(f.Q),f.URLS[0],stamp,stamp,'1'*64]
  self.assertTrue(s.active(row,stamp));self.assertFalse(s.active(row,stamp+s.TTL));self.assertFalse(s.active(row,stamp-1))
