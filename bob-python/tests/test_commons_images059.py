import json,unittest
import commons_images059 as c
class Commons(unittest.TestCase):
 def test_parse(self):
  image={'title':'File:Wood texture.jpg','ns':6,'index':1,'imageinfo':[{'mime':'image/jpeg','width':512,'height':256,'extmetadata':{'LicenseShortName':{'value':'CC BY-SA 4.0'}}}]}
  audio={**image,'title':'File:music.mp3','imageinfo':[{'mime':'audio/mpeg','width':1,'height':1}]}
  r=c.parse(json.dumps({'query':{'pages':[image,audio]}}).encode(),'wood texture')
  self.assertEqual(len(r['links']),1)
  self.assertIn('512 × 256 px; deklarowana licencja: CC BY-SA 4.0',r['links'][0]['snippet'])
  self.assertEqual(r['links'][0]['url'],'https://commons.wikimedia.org/wiki/File%3AWood_texture.jpg')
  with self.assertRaises(ValueError):c.parse(json.dumps({'query':{'pages':[audio]}}).encode(),'wood')
 def test_route(self):
  self.assertEqual(c.request('Wyszukaj tekstury w Wikimedia Commons wood texture'),'wood texture')
  self.assertEqual(c.check('wood texture'),'wood texture')
  for bad in ['password secret','foo OR bar','foo@bar.com','site:private.org']:
   with self.assertRaises(ValueError):c.check(bad)
