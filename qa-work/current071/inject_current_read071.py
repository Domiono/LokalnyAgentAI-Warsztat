"""Disposable QA only: instrument actual native pilot byte-reader before I/O, no fake result."""
import os,sys,pathlib
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1'
p=pathlib.Path(sys.argv[1])/'src/pl/localagent/ai/MainActivity.java';s=p.read_text()
a='''return new NativeReadPilot070(hash(folder.toString()),new NativeReadPilot070.Source(){
            public boolean available(String path)throws Exception{return Objects.equals(folder,tree)&&GoalFlow068.lexical(path)&&!GoalFlow068.autoPrivate(path)&&projectAssetExists(path);}
            public byte[] read(String path)throws Exception{
                if(!available(path))throw new IOException(NativeReadPilot070.HOLD);'''
b=a+'''
                if(!java.util.Arrays.asList("Logo.png","Mono.wav","Tabela.csv").contains(path))throw new IOException("QA synthetic source only");
                android.util.Log.i("BobCurrent071","QA_SOURCE_READ "+path);'''
assert s.count(a)==1;p.write_text(s.replace(a,b))
