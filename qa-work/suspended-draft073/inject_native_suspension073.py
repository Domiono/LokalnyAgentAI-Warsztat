"""QA only: source markers for exact synthetic fixture, no mock store or picker."""
import os,pathlib,sys,hashlib
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and sys.argv[1:]==["--test-only"]
p=pathlib.Path("bob-android/src/pl/localagent/ai/MainActivity.java")
assert hashlib.sha256(p.read_bytes()).hexdigest()=="b2cc7e5b43c537ed349bee79775efe8f235cd0a99885378837d4d5e5c885c6d0"
s=p.read_text()
a="""            public byte[] read(String path)throws Exception{
                if(!available(path))throw new IOException(NativeReadPilot070.HOLD);"""
b=a+"""
                if(!java.util.Arrays.asList("Szkic.png","Towar.csv").contains(path))throw new IOException("QA synthetic source only");
                android.util.Log.i("BobSuspend073","QA_SOURCE_READ "+path);"""
assert s.count(a)==1
p.write_bytes(s.replace(a,b).encode())
print(hashlib.sha256(p.read_bytes()).hexdigest(),"QA MainActivity synthetic source read markers only")
