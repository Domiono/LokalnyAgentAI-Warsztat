"""QA-only capture trace and bounded race hooks; require disposable debug build."""
import hashlib,os
from pathlib import Path
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1'
p=Path('bob-android/src/pl/localagent/ai/MainActivity.java');raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='5b3acb595ef8ed293e650483d48551d6157ddd90c4de24259bb9244ec75acbb6'
s=raw.decode()
def once(a,b):
 global s
 assert s.count(a)==1,a;s=s.replace(a,b)
once('    // Health-only exact SAF identity;', '''    // QA disposable only. Real provider read/grant checks remain production code.
    private void qaHealthBarrier074(String event,String path)throws Exception{
        File flag=new File(getFilesDir(),"qa_health_barrier074");
        if(!flag.isFile())return;
        String action;try(InputStream in=new FileInputStream(flag)){action=readBounded(in,128).trim();}
        if(!action.equals(event+":"+path))return;
        android.util.Log.i("BobHealth074","QA_BARRIER "+event+" "+path);
        long end=android.os.SystemClock.elapsedRealtime()+8000;
        while(flag.exists()&&android.os.SystemClock.elapsedRealtime()<end)Thread.sleep(40);
        if(flag.exists())throw new IOException("QA barrier timeout");
    }
    private void qaHealthGrant074(Uri folder,String path)throws Exception{
        File flag=new File(getFilesDir(),"qa_health_revoke074");
        if(!flag.isFile())return;
        String action;try(InputStream in=new FileInputStream(flag)){action=readBounded(in,128).trim();}
        if(!action.equals(path))return;
        if(!flag.delete())throw new IOException("QA revoke flag");
        getContentResolver().releasePersistableUriPermission(folder,Intent.FLAG_GRANT_READ_URI_PERMISSION);
        if(projectGrantValid())throw new IOException("QA actual grant still present");
        android.util.Log.i("BobHealth074","QA_GRANT_READ_RELEASED "+path);
    }
    // Health-only exact SAF identity;''')
needle='''                byte[] raw;try(InputStream in=getContentResolver().openInputStream(u)){if(in==null)throw new IOException(NativeReadPilot070.HOLD);raw=ArtifactPhoto.readBounded(in,4*1024*1024);}
                if(!healthOwner()||pilotStop070!=null&&pilotStop070.get()||!u.equals(nativeHealthDocument074(folder,path)))throw new IOException(NativeReadPilot070.HOLD);
                return raw;'''
once(needle,'''                android.util.Log.i("BobHealth074","QA_SOURCE_OPEN "+path);
                byte[] raw;try(InputStream in=getContentResolver().openInputStream(u)){if(in==null)throw new IOException(NativeReadPilot070.HOLD);raw=ArtifactPhoto.readBounded(in,4*1024*1024);}
                qaHealthGrant074(folder,path);
                if(!healthOwner()||pilotStop070!=null&&pilotStop070.get()||!u.equals(nativeHealthDocument074(folder,path)))throw new IOException(NativeReadPilot070.HOLD);
                android.util.Log.i("BobHealth074","QA_SOURCE_CAPTURE "+path+" "+hex(MessageDigest.getInstance("SHA-256").digest(raw)));
                qaHealthBarrier074("capture",path);
                return raw;''')
needle='try{host=nativePilotHost070(folder);result=state.run(history,host,scope,'
once(needle,'try{host=nativePilotHost070(folder);if(NativeHealth074.mode(scope))qaHealthBarrier074("run","owner");result=state.run(history,host,scope,')
needle='if("awaiting_final".equals(healthView.get("status"))&&!stop.get()&&!closed&&nativeReadForeground071.current(foregroundTicket,appHidden))healthProof=healthSession.prepareFull(history);'
once(needle,'if("awaiting_final".equals(healthView.get("status"))&&!stop.get()&&!closed&&nativeReadForeground071.current(foregroundTicket,appHidden)){healthProof=healthSession.prepareFull(history);qaHealthBarrier074("publish","owner");}')
once('return new AndroidReadState070(prefs,PilotKeys070.live(create),PilotKeys070.run(false));','AndroidReadState070 qaState=new AndroidReadState070(prefs,PilotKeys070.live(create),PilotKeys070.run(false));if(!PilotKeys070.exists(PilotKeys070.PILOT))throw new IOException("QA key missing");android.util.Log.i("BobHealth074","QA_KEY_HANDLE_PRESENT");return qaState;')
data=s.encode();p.write_bytes(data);print('QA_ONLY_MAINACTIVITY_SHA256',hashlib.sha256(data).hexdigest())
