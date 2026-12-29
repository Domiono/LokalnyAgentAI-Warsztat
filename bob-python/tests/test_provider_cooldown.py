import unittest
from unittest.mock import patch
import public_web
import web_search
class TestProviderCooldown(unittest.TestCase):
 def setUp(self): public_web.HOST_COOLDOWN.clear()
 def tearDown(self): public_web.HOST_COOLDOWN.clear()
 def test_ddg_limit_blocks_second_network_attempt_and_reader(self):
  class Reply:
   status=429
   def getheader(self,k,default=None):return "60" if k=="Retry-After" else default
  class Conn:
   n=0
   def __init__(self,*a):Conn.n+=1
   def request(self,*a,**kw):pass
   def getresponse(self):return Reply()
   def close(self):pass
  with patch.object(web_search,"PinnedHTTPS",Conn),patch.object(web_search,"pinned_ip",return_value="1.1.1.1"):
   for _ in range(2):
    with self.assertRaises(public_web.RateLimit):web_search.general_html("fotosynteza")
   self.assertEqual(Conn.n,1)
  with patch.object(public_web,"pinned_ip",side_effect=AssertionError("network after 429")):
   with self.assertRaises(public_web.RateLimit):public_web.read_url("https://html.duckduckgo.com/")
  public_web.check_cooldown("pl.wikipedia.org")
 def test_specialized_limit_and_independent_fallback(self):
  class Reply:
   status=429
   def getheader(self,k,default=None):return "60"
  class Conn:
   n=0
   def __init__(self,*a):Conn.n+=1
   def request(self,*a,**kw):pass
   def getresponse(self):return Reply()
   def close(self):pass
  with patch.object(web_search,"PinnedHTTPS",Conn),patch.object(web_search,"pinned_ip",return_value="1.1.1.1"):
   for _ in range(2):
    with self.assertRaises(public_web.RateLimit):web_search.specialized("wiki","fotosynteza")
   self.assertEqual(Conn.n,1)
  public_web.check_cooldown("api.github.com")
 def test_fallback_explicit_scope(self):
  try:public_web.record_rate_limit(web_search.HOST,"60")
  except public_web.RateLimit:pass
  with patch.object(web_search,"pinned_ip",side_effect=AssertionError("blocked provider hit")),patch.object(web_search,"specialized",return_value={"provider":"Wiki","links":[]}) as fallback:
   r=web_search.search("fotosynteza")
   fallback.assert_called_once_with("wiki","fotosynteza")
   self.assertEqual(r["scope"],"wiki")
   self.assertIn("ogólne niedostępne (limit odczytów)",r["provider"])
