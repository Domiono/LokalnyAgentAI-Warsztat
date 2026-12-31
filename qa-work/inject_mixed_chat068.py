"""QA-only seed static mixed history, real View identities and ART allocation timing."""
import os,sys,shutil
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];src=root/"bob-android/src/pl/localagent/ai"
p=src/"MainActivity.java";s=p.read_text()
shutil.copy2(root/"bob-android/TestMixedAppend068.java",src/"TestMixedAppend068.java")
a='        renderChat();refreshChatActions();\n'
b='''        if(qaMixed068()&&!new File(getFilesDir(),"qa-mixed-seeded").isFile()){
            try{
                chatHistory=new JSONArray();
                for(int i=0;i<24;i++){
                    boolean image=i>=13&&i<=19&&i%2==1;
                    chatHistory=ChatProtocol.append(chatHistory,i%2==0?"user":"assistant","QA tekst "+i);
                    if(image){
                        byte[] raw=new byte[512*512*3],line=new byte[512*3];java.util.Random rng=new java.util.Random(i+68);
                        for(int y=0;y<512;y+=4){rng.nextBytes(line);for(int k=0;k<4;k++)System.arraycopy(line,0,raw,(y+k)*line.length,line.length);}
                        String name=ChatMedia.save(chatMediaDir(),MaterialEngine.png(512,raw,3));
                        ChatMedia.attach(chatHistory.getJSONObject(chatHistory.length()-1),name,null);
                    }
                }
                if(!prefs.edit().putString("chat_history",chatHistory.toString()).commit())throw new IOException("QA seed journal");
                new File(getFilesDir(),"qa-mixed-seeded").createNewFile();
            }catch(Exception e){throw new RuntimeException(e);}
        }
'''+a
assert s.count(a)==1;s=s.replace(a,b)
a='    private boolean previewMemoryLow065(){'
b='''    private boolean qaMixed068(){return new File(getFilesDir(),"qa-mixed068").isFile();}
    private boolean qaMixedOld068(){return new File(getFilesDir(),"qa-mixed-old068").isFile();}
    private long qaMixedAlloc068(){
        String v=android.os.Debug.getRuntimeStat("art.gc.bytes-allocated");
        if(v==null)throw new AssertionError("ART allocated bytes unavailable");
        return Long.parseLong(v);
    }
'''+a
assert s.count(a)==1;s=s.replace(a,b)
a='''    private boolean appendPlainRender065(JSONArray previous){
        if(chatPanel==null'''
b='''    private boolean appendPlainRender065(JSONArray previous){
        long qaStart=qaMixed068()?System.nanoTime():0,qaAlloc=qaMixed068()?qaMixedAlloc068():0;
        if(chatPanel==null'''
assert s.count(a)==1;s=s.replace(a,b)
a='''        if(drop<0)drop=staticMediaReuse068(previous);
        if(drop<0)return false;'''
b='''        if(drop<0&&!qaMixedOld068())drop=staticMediaReuse068(previous);
        if(drop<0)return false;
        View[] qaKeep=null;
        if(qaMixed068()){qaKeep=new View[chatPanel.getChildCount()-drop];for(int i=0;i<qaKeep.length;i++)qaKeep[i]=chatPanel.getChildAt(i+drop);}
'''
assert s.count(a)==1;s=s.replace(a,b)
a='''        refreshChatActions();showLatestReply();
        return true;
    }
    private void renderChat(){'''
b='''        refreshChatActions();showLatestReply();
        if(qaKeep!=null){
            for(int i=0;i<qaKeep.length;i++)if(qaKeep[i]!=chatPanel.getChildAt(i))throw new AssertionError("QA kept View identity lost");
            android.util.Log.i("BobMixedQA","append kept="+qaKeep.length+" open="+chatPreviews.openedCount()+" ns="+(System.nanoTime()-qaStart)+" alloc="+(qaMixedAlloc068()-qaAlloc));
        }
        return true;
    }
    private void renderChat(){
        long qaStart=qaMixed068()?System.nanoTime():0,qaAlloc=qaMixed068()?qaMixedAlloc068():0;'''
assert s.count(a)==1;s=s.replace(a,b)
a='''        renderedHistory065=chatHistory;
        refreshChatActions();showLatestReply();
    }
'''
b='''        renderedHistory065=chatHistory;
        refreshChatActions();showLatestReply();
        if(qaMixed068())android.util.Log.i("BobMixedQA","full kept=0 open="+chatPreviews.openedCount()+" ns="+(System.nanoTime()-qaStart)+" alloc="+(qaMixedAlloc068()-qaAlloc));
    }
'''
assert s.count(a)==1;s=s.replace(a,b)
a='    private int staticMediaReuse068(JSONArray previous){'
b=a+"""
        if(qaMixed068()&&new File(getFilesDir(),"qa-mixed-tamper").delete()){
            try{
                for(int i=0;i<previous.length();i++){
                    JSONObject r=previous.optJSONObject(i);if(r==null||!ChatMedia.validName(r.optString("image")))continue;
                    File f=new File(chatMediaDir(),r.optString("image"));long stamp=f.lastModified();byte[] raw=java.nio.file.Files.readAllBytes(f.toPath());raw[raw.length-1]^=1;java.nio.file.Files.write(f.toPath(),raw);
                    if(!f.setLastModified(stamp))throw new IOException("QA timestamp");
                    if(ChatMedia.matchesFile(f,ArtifactPhoto.MAX_PNG))throw new IOException("QA integrity unexpectedly accepted");
                    android.util.Log.i("BobMixedQA","tampered "+f.getName());break;
                }
            }catch(Exception e){throw new RuntimeException(e);}
        }
"""
assert s.count(a)==1;s=s.replace(a,b)
p.write_text(s)
