import unittest,time
from email.utils import formatdate
from unittest.mock import patch
import zlib
def make(rows):
 return b"# Sphinx inventory version 2\n# Project: example\n# Version: 1\n# The remainder of this file is compressed using zlib.\n"+zlib.compress(("\n".join(rows)+"\n").encode())
import docs_discovery as d
import public_web
class TestInventoryCache(unittest.TestCase):
 def setUp(self):d._CACHE.clear()
 def tearDown(self):d._CACHE.clear()
 def test_ttl(self):
  now=1000000
  h={"Cache-Control":"public, max-age=3600","Date":formatdate(now-20,usegmt=True),"Age":"40"}
  self.assertEqual(d.cache_ttl(h,now),600)
  for extra in ("private","no-cache","no-store","max-age=20"):
   self.assertEqual(d.cache_ttl({**h,"Cache-Control":h["Cache-Control"]+","+extra},now),0)
  for key,val in (("Set-Cookie","a=b"),("Vary","Accept"),("Age","bogus"),("Date","bogus"),("Cache-Control","max-age=50")):
   self.assertEqual(d.cache_ttl({**h,key:val},now),0)
  self.assertEqual(d.cache_ttl({**h,"Cache-Control":"public,max-age=50"},now),10)
 def test_fetch_cache_exact_root_and_cooldown(self):
  raw=make(["export std:doc -1 model_export.html model export glTF"])
  root="https://docs.blender.org/manual/en/latest/"
  class Headers:
   def get_all(self,k):return {"Cache-Control":["public, max-age=300"],"Date":[formatdate(time.time(),usegmt=True)]}.get(k,[])
  class Resp:
   status=200;headers=Headers()
   def read(self,n):return raw
   def getheader(self,k,default=None):return default
  class Conn:
   n=0
   def __init__(self,*args):Conn.n+=1
   def request(self,*args,**kwargs):pass
   def getresponse(self):return Resp()
   def close(self):pass
  with patch.object(public_web,"PinnedHTTPS",Conn),patch.object(public_web,"pinned_ip",return_value="1.1.1.1"):
   self.assertEqual(d.fetch(root),(root,raw))
   self.assertEqual(d.fetch(root),(root,raw))
   self.assertEqual(Conn.n,1)
   other=root.replace("latest","4.8")
   d.fetch(other);self.assertEqual(Conn.n,2)
   with patch.object(public_web,"check_cooldown",side_effect=public_web.RateLimit("limit")):
    with self.assertRaises(public_web.RateLimit):d.fetch(root)
   self.assertEqual(Conn.n,2)
 def test_bound_and_expiry(self):
  raw=make(["export std:doc -1 model_export.html model export glTF"])
  roots=["https://docs.blender.org/manual/en/"+str(i)+"/" for i in range(4)]
  for r in roots:d.cache_put(r,raw,30,now=100)
  self.assertEqual(len(d._CACHE),3)
  self.assertIsNone(d.cache_get(roots[0],110))
  self.assertEqual(d.cache_get(roots[1],110),raw)
  self.assertIsNone(d.cache_get(roots[1],130))
  with self.assertRaises(ValueError):d.cache_put(roots[0],b"bad",30,now=100)
  self.assertNotIn(roots[0],d._CACHE)
