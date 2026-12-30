import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,markdown_html058 as h
from markdown_html_fixture058 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Markdown(unittest.TestCase):
 def test_escape(self):
  data=h.convert(FILES['notes.md'].encode()).decode();self.assertIn('<h1>Zorza QA</h1>',data);self.assertIn('<ul>\n<li>punkt A</li>',data);self.assertIn('&lt;script&gt;',data);self.assertNotIn('<script>',data);self.assertIn('<pre><code>print(&quot;&lt;b&gt;&quot;)</code></pre>',data);self.assertIn("default-src 'none'",data)
  with self.assertRaises(ValueError):h.convert(FILES['bad.md'].encode())
 def test_chat(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,t in FILES.items():(root/name).write_text(t,encoding="utf-8")
   m=Memory(root/'m.sqlite');s=gui.State(Workspace(root),m,NoModel());self.assertIn('Zapisano osobny dokument HTML',s.action('chat_send',{'text':'Zamień Markdown notes.md na output.html'})['answer']);self.assertIn('Zorza QA',(root/'output.html').read_text(encoding="utf-8"));self.assertIn('Nie nadpisałem',s.action('chat_send',{'text':'Zamień notes.md na existing.html'})['answer']);self.assertIn('Nie potwierdziłem',s.action('chat_send',{'text':'Zamień bad.md na held.html'})['answer']);self.assertFalse((root/'held.html').exists());self.assertEqual(FILES,{n:(root/n).read_text(encoding="utf-8") for n in FILES});m.db.close()
