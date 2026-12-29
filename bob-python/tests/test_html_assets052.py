import tempfile,unittest
from pathlib import Path
from agent import Workspace
from html_assets052 import run,request
class HtmlAssetsTests(unittest.TestCase):
 def test_assets_and_unknown(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d);(r/'sub').mkdir();(r/'sub'/'style.css').write_text('body{}')
   src='<link rel="stylesheet" href="./style.css?v=2"><img src="missing.png"><script src="https://example.org/a.js"></script><img src="data:image/png;base64,abc"><img src="../token.txt"><a href="ignore.html">link</a><script>var x="<img src=ignore>";</script>'
   (r/'sub'/'index.html').write_text(src);ans=run(Workspace(r),'sub/index.html')
   self.assertIn("Zasoby HTML: 5; lokalne istniejące 1; brak 1; zewnętrzne 1; osadzone 1; niepotwierdzone 1",ans);self.assertNotIn("token.txt",ans);self.assertNotIn("example.org",ans)
   self.assertEqual((r/'sub'/'index.html').read_text(),src)
   self.assertEqual(request("Sprawdź zasoby HTML w pliku sub/index.html"),"sub/index.html")
