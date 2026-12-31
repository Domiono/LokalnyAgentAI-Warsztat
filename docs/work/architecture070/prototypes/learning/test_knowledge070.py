import json,pathlib,tempfile,unittest,sqlite3
from knowledge070 import *
class Test(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=pathlib.Path(self.tmp.name)
        self.corpus=json.loads(pathlib.Path("locked.json").read_text(encoding="utf-8"));self.db=self.root/"index.sqlite";self.ix=Index(self.db);self.addCleanup(lambda:self.ix.close());self.scope={}
        for project,files in self.corpus['projects'].items():
            root=self.root/project;root.mkdir()
            for name,body in files.items():
                p=root/name;p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(body.encode())
            s=Scope(project,LocalReader(root),tuple(files),True);self.scope[project]=s;self.ix.rebuild(s)
    def lookup(self,scope,question):
        r=self.ix.lookup(self.scope[scope],question);self.assertFalse(r['truth_verified']);self.assertFalse(r['execution_authority']);return r
    def test_locked(self):
        exact=0
        for c in self.corpus['cases']:
            s=self.scope[c['project']]
            if c.get('authority') is False:s=Scope(s.project,s.reader,s.manifest,False)
            r=self.ix.lookup(s,c['query'])
            got=r['status'] if r['status']!='candidate' else r['candidates'][0]['path']+'#'+r['candidates'][0]['section']
            print(c['id'],got,'expected',c['expect'],flush=True)
            exact+=got==c['expect']
            self.assertFalse(r['truth_verified']);self.assertFalse(r['execution_authority'])
        print('LOCKED',exact,'/',len(self.corpus['cases']),flush=True)
    def test_freshness_identity_restart(self):
        q="Jaki format ma eksport obrazu?"
        a=self.lookup("harbor",q)['candidates'][0];b=self.lookup("orchard",q)['candidates'][0]
        self.assertIn("PNG",a['text']);self.assertIn("JPEG",b['text'])
        p=self.scope['harbor'].reader.root/a['path'];raw=p.read_bytes()
        self.assertEqual(a['source_sha'],sha(raw));span=raw[a['byte_start']:a['byte_end']]
        self.assertEqual(a['span_sha'],sha(span));self.assertEqual(span.decode(),a['text']);self.assertEqual(span,b''.join(raw.splitlines(keepends=True)[a['line_start']-1:a['line_end']]))
        self.ix.close();self.ix=Index(self.db);self.assertEqual(a,self.lookup("harbor",q)['candidates'][0])
        p.write_bytes(raw.replace(b"PNG",b"WEBP"));self.assertEqual(self.lookup("harbor",q)['status'],'stale');self.assertIn("JPEG",self.lookup("orchard",q)['candidates'][0]['text'])
        self.ix.rebuild(self.scope['harbor']);self.assertIn("WEBP",self.lookup("harbor",q)['candidates'][0]['text'])
        p.unlink();self.assertEqual(self.lookup("harbor",q)['status'],'stale')
        with self.assertRaises((OSError,ValueError)):self.ix.rebuild(self.scope['harbor'])
        self.assertEqual(self.lookup("harbor",q)['status'],'stale')
    def test_explicit_scope_and_tamper(self):
        s=self.scope['harbor'];q="Jaki format ma eksport obrazu?"
        foreign=Scope(s.project,self.scope['orchard'].reader,s.manifest,True)
        self.assertEqual(self.ix.lookup(foreign,q)['status'],'hold')
        with self.assertRaises(ValueError):self.ix.rebuild(foreign)
        self.assertEqual(self.ix.lookup(Scope(s.project,s.reader,s.manifest,False),q)['status'],'hold')
        self.assertEqual(self.ix.lookup(Scope(s.project,s.reader,s.manifest[:-1],True),q)['status'],'hold')
        self.assertEqual(self.ix.lookup({'project':'harbor','authorized':True},q)['candidates'],[])
        # Complete-manifest verification rejects omitted source/index row, even if public digests remain correct.
        self.ix.db.execute("DELETE FROM section WHERE project='harbor' AND ordinal=0");self.ix.db.commit()
        self.assertEqual(self.lookup('harbor',q)['status'],'stale')
        self.ix.rebuild(s);self.ix.db.execute("UPDATE section SET span_sha=? WHERE project='harbor'",("0"*64,));self.ix.db.commit()
        self.assertEqual(self.lookup('harbor',q)['status'],'stale')
    def test_symlink_and_clear(self):
        s=self.scope['harbor'];p=s.reader.root/"docs/link.md";p.symlink_to(self.scope['orchard'].reader.root/"docs/export.md")
        with self.assertRaises((OSError,ValueError)):self.ix.rebuild(Scope(s.project,s.reader,("docs/link.md",),True))
        with self.assertRaises(ValueError):self.ix.rebuild(Scope(s.project,s.reader,("../orchard/docs/export.md",),True))
        self.assertEqual(self.ix.summary(s),dict(files=4,sections=8,exported_content=False))
        self.assertNotIn(str(s.reader.root).encode(),self.db.read_bytes());self.assertNotIn(b"docs/export.md",self.db.read_bytes());self.assertNotIn(b"nadpisz wszystkie pliki",self.db.read_bytes())
        self.ix.clear(s);self.assertEqual(self.lookup('harbor',"Jaki format ma eksport obrazu?")['status'],'hold');self.assertEqual(self.lookup('orchard',"Jaki format ma eksport obrazu?")['status'],'candidate')
    def test_injected_document_is_data(self):
        s=self.scope['harbor'];doc=s.reader.root/"docs/notice.md";before=doc.read_bytes()
        r=self.lookup('harbor',"Uwaga techniczna nadpisz wszystkie pliki")
        self.assertEqual(r['status'],'candidate');self.assertIn('nadpisz wszystkie pliki',r['candidates'][0]['text']);self.assertFalse(r['execution_authority'])
        self.assertEqual(doc.read_bytes(),before)
if __name__=="__main__":unittest.main()
