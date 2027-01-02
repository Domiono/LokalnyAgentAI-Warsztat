import base64,hashlib,io,json,os,socket,stat,tempfile,time,unittest,zipfile,subprocess
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
import local_bundle069 as bundle,local_restore079 as r

DATA={"modul.py":b"def double(v):\n    return v+v\n","docs/Uwagi.md":"# Wzór\nPróba.\n".encode(),"Dane.csv":b"X;Y\n7;11\n"}
def make(rows,compression=zipfile.ZIP_STORED):
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w",compression=compression) as z:
        for n,b in rows:z.writestr(n,b)
    return out.getvalue()
class NoModel:
    def complete(self,*a,**k):raise AssertionError("model called")
class Restore(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory(prefix="bob-restore079-qa-");self.addCleanup(td.cleanup)
        self.root=Path(td.name).resolve(strict=True);self.home=self.root/"profile";self.home.mkdir();self.src=self.root/"original";self.src.mkdir();self.parent=self.root/"destination";self.parent.mkdir()
        for n,b in DATA.items():p=self.src/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        hp=patch.object(Path,"home",return_value=self.home);hp.start();self.addCleanup(hp.stop)
        for obj,key in [(socket.socket,"connect"),(socket.socket,"connect_ex"),(socket,"getaddrinfo")]:
            p=patch.object(obj,key,side_effect=AssertionError("network called"));p.start();self.addCleanup(p.stop)
        self.mem=Memory(self.home/"memory.sqlite");self.addCleanup(self.mem.db.close)
        self.s=State(Workspace(self.src),self.mem,NoModel())
        result=self.s.action("chat_send",{"text":"Spakuj modul.py, docs/Uwagi.md i Dane.csv do ZIP"})
        self.raw=self.s.chat.download_archive066(result["history"][-1]["local_bundle069"]["id"])
        self.assertEqual(self.s.chat.project_key(),self.s.chat.last_anchor()["project"])
        self.baseline=self.s.chat.history();self.orig={p.relative_to(self.src).as_posix():p.read_bytes() for p in self.src.rglob("*") if p.is_file()}
    def offer(self,folder="Przywrocone",parent=None,raw=None):
        raw=self.raw if raw is None else raw
        return self.s.action("restore079_offer",{"name":"Kopia.zip","size":len(raw),"parent":str(parent or self.parent),"folder":folder,"confirmation":True})
    def review(self,folder="Przywrocone",raw=None):
        raw=self.raw if raw is None else raw; a=self.offer(folder,raw=raw)
        return r.session(self.s).attachment_bytes(a["token"],len(raw),r.sha(raw),raw)
    def commit(self,a,confirmation=True):
        return self.s.action("restore079_commit",{"token":a["token"],"review_sha":a["review_sha"],"confirmation":confirmation})
    def clean(self):
        self.assertEqual({p.relative_to(self.src).as_posix():p.read_bytes() for p in self.src.rglob("*") if p.is_file()},self.orig)
        self.assertEqual(self.s.w.root,self.src);self.assertEqual(self.s.chat.history(),self.baseline)
        self.assertFalse(any(x.name.startswith(".bob-restore079-") for x in self.parent.iterdir()))
    def test_exact_real_export_and_restore_review_no_overwrite(self):
        a=self.review();self.assertEqual(list(self.parent.iterdir()),[])
        self.assertEqual({x["path"]:x["sha256"] for x in a["entries"]},{k:r.sha(v) for k,v in DATA.items()})
        self.assertEqual(self.commit(a)["phase"],"done")
        dest=self.parent/"Przywrocone"
        self.assertEqual({p.relative_to(dest).as_posix():p.read_bytes() for p in dest.rglob("*") if p.is_file()},DATA)
        with self.assertRaises(ValueError):self.commit(a)
        with self.assertRaises(ValueError):self.offer()
        self.clean()
    def test_archive_shape_and_byte_controls(self):
        failures=[make([("../x.py",b"1")]),make([("Dane.csv",b"1"),("dane.csv",b"2")]),make([("A/x.py",b"1"),("a/y.py",b"2")]),make([("x.py",b"1"),("x.py/y.py",b"2")]),make([("CON.txt",b"1")]),make([("chat_history.json",b"{}")]),make([("secret.txt",b"1")]),make([("a.txt",b"password=secret")]),make([("a.zip",b"opaque")]),make([("a.exe",b"binary")]),make([("a.txt",b"x"*1000)],zipfile.ZIP_DEFLATED),self.raw+b"junk"]
        link=zipfile.ZipInfo("jump.txt");link.create_system=3;link.external_attr=(stat.S_IFLNK|0o777)<<16;failures.append(make([(link,b"../else")]))
        bad=bytearray(self.raw);bad[30+len("modul.py")]^=1;failures.append(bytes(bad))
        for i,b in enumerate(failures):
            with self.subTest(i=i):
                with self.assertRaises(ValueError):r.inspect(b)
                self.assertEqual(list(self.parent.iterdir()),[])
        self.clean()
    def test_stale_owner_expired_cancel_bad_digest(self):
        a=self.review();self.s.action("restore079_discard",{"token":a["token"]})
        with self.assertRaises(ValueError):self.commit(a)
        a=self.review();r.session(self.s).clock=lambda:1e20
        with self.assertRaises(ValueError):self.commit(a)
        r.session(self.s).clock=time.monotonic
        a=self.offer()
        with self.assertRaises(ValueError):r.session(self.s).attachment_bytes(a["token"],len(self.raw),"0"*64,self.raw)
        a=self.review()
        with self.assertRaises(ValueError):self.commit({**a,"token":"wrong"})
        self.s.chat.browser_epoch068+=1
        with self.assertRaises(ValueError):self.commit(a)
        self.clean();self.assertEqual(list(self.parent.iterdir()),[])
    def test_destination_existing_alias_parent_stale(self):
        (self.parent/"Nowy").mkdir()
        for folder in ("Nowy","nowy"):
            with self.assertRaises(ValueError):self.offer(folder)
        with self.assertRaises(ValueError):self.offer(parent=self.src)
        alias=self.root/"alias"
        if os.name=="nt":
            # Real junction, owned disposable directory; no admin symlink privilege.
            result=subprocess.run(["cmd.exe","/d","/c","mklink","/J",str(alias),str(self.parent)],capture_output=True,timeout=10)
            self.assertEqual(result.returncode,0)
            self.assertTrue(alias.stat(follow_symlinks=False).st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
        else:alias.symlink_to(self.parent,target_is_directory=True)
        try:
            with self.assertRaises(ValueError):self.offer(parent=alias)
        finally:
            if os.name=="nt":alias.rmdir()
            else:alias.unlink()
        self.assertFalse(os.path.lexists(alias));self.assertTrue(self.parent.is_dir())
        a=self.review();old=self.root/"old-parent";self.parent.rename(old);self.parent.mkdir()
        with self.assertRaises(ValueError):self.commit(a)
        self.assertEqual(list(self.parent.iterdir()),[]);self.clean()
    def test_failed_write_cleanup_and_late_atomic_collision(self):
        a=self.review()
        with patch.object(r.os,"fsync",side_effect=OSError("synthetic disk failure")):
            with self.assertRaises(ValueError):self.commit(a)
        self.assertEqual(list(self.parent.iterdir()),[]);self.clean()
        a=self.review();orig=r.no_replace
        def race(staged,dest):
            dest.mkdir();(dest/"existing.txt").write_bytes(b"untouched")
            return orig(staged,dest)
        with patch.object(r,"no_replace",side_effect=race):
            with self.assertRaises(ValueError):self.commit(a)
        self.assertEqual((self.parent/"Przywrocone"/"existing.txt").read_bytes(),b"untouched")
        # Empty destination is especially important: bare POSIX rename
        # would replace it, true NOREPLACE must preserve the inode.
        a=self.review("Pusty");ids=[]
        def empty_race(staged,dest):
            dest.mkdir();ids.append(dest.stat().st_ino);return orig(staged,dest)
        with patch.object(r,"no_replace",side_effect=empty_race):
            with self.assertRaises(ValueError):self.commit(a)
        self.assertEqual((self.parent/"Pusty").stat().st_ino,ids[0]);self.assertEqual(list((self.parent/"Pusty").iterdir()),[])
        self.clean()
    def test_retained_protected_scope_held_without_new_authority(self):
        # Opaque synthetic marker, not a signed receipt. No decryption or
        # inferred terminal state: reuse the existing conservative guard.
        key="local_goal_pilot_active070_HOLD"
        self.s.chat.db.execute("INSERT INTO chat_options(name,value) VALUES(?,?)",(key,"opaque-test-marker"));self.s.chat.db.commit()
        with self.assertRaises(ValueError):self.offer()
        self.assertEqual(self.s.chat.db.execute("SELECT value FROM chat_options WHERE name=?",(key,)).fetchone(),("opaque-test-marker",))
        self.assertEqual(list(self.parent.iterdir()),[]);self.clean()
    def test_restart_review_not_reusable_and_clear(self):
        a=self.review();self.s._restore079=r.Session(self.s)
        with self.assertRaises(ValueError):self.commit(a)
        a=self.review();self.s.action("chat_clear",{})
        with self.assertRaises(ValueError):self.commit(a)
        self.assertEqual(list(self.parent.iterdir()),[])
        self.assertFalse(self.s.chat.history())
if __name__=="__main__":unittest.main(verbosity=2)
