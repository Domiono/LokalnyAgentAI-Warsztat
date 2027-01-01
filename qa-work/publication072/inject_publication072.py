"""Disposable debug overlay only, exact anchors. No real user files or keys."""
import os
from pathlib import Path
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1"
root=Path("bob-android/src/pl/localagent/ai")
p=root/"MainActivity.java";s=p.read_text()
o='    private volatile java.util.concurrent.atomic.AtomicBoolean pilotStop070;'
assert s.count(o)==1
s=s.replace(o,o+'\n    private final String qaPublicationOwner072=java.util.UUID.randomUUID().toString().replace("-","");')
start='boolean returning=appHidden;appHidden=false;criticalMemory=false;'
stop='super.onStop();nativeReadForeground071.revoke();resetBrowserReview071();programEpoch070++;appHidden=true;'
for old,kind in ((start,"QA_START"),(stop,"QA_STOP")):
 assert s.count(old)==1
 s=s.replace(old,old+'android.util.Log.i("BobPublish072","'+kind+' owner="+qaPublicationOwner072);')

a="final AndroidReadState070.Publication publication=prepared;"
b=a+'if(publication!=null){android.util.Log.i("BobPublish072","QA_READY owner="+qaPublicationOwner072);try{Thread.sleep(30000);}catch(InterruptedException e){Thread.currentThread().interrupt();}}'
assert s.count(a)==1;s=s.replace(a,b)
a="if(pilotStop070!=stop)return;pilotStop070=null;activeGoalStop068=null;busy=false;researchStopButton.setVisibility(View.GONE);"
assert s.count(a)==1;s=s.replace(a,'android.util.Log.i("BobPublish072","QA_CALLBACK current="+nativeReadForeground071.current(foregroundTicket,appHidden)+" queued="+(pilotNext070!=null)+" owner="+qaPublicationOwner072);'+a)
a="chatHistory=state.commitPublication(chatHistory,publication);renderChat();"
assert s.count(a)==1;s=s.replace(a,'chatHistory=state.commitPublication(chatHistory,publication);android.util.Log.i("BobPublish072","QA_COMMITTED");renderChat();')
a="}catch(Exception e){showChatStatus(NativeReadPilot070.HOLD);}"
# Restrict replacement to nativePilotRun070 callback, not unrelated catches.
start=s.index("private void nativePilotRun070(");end=s.index("private void ",start+1)
part=s[start:end];assert part.count(a)==1
s=s[:start]+part.replace(a,'}catch(Exception e){android.util.Log.i("BobPublish072","QA_HELD");showChatStatus(NativeReadPilot070.HOLD);}')+s[end:]
a="if(!available(path)||!u.equals(resolveAny(path)))throw new IOException(NativeReadPilot070.HOLD);"
assert s.count(a)==1;s=s.replace(a,a+'android.util.Log.i("BobPublish072","QA_SOURCE_READ");')
p.write_text(s)
p=root/"AndroidReadState070.java";s=p.read_text()
a='for(Map.Entry<String,String> entry:proof.identities.entrySet())if(!entry.getValue().equals(proof.host.source.publicationIdentity(entry.getKey())))throw new IOException(NativeReadPilot070.HOLD);'
b='for(Map.Entry<String,String> entry:proof.identities.entrySet()){String current=proof.host.source.publicationIdentity(entry.getKey());boolean same=entry.getValue().equals(current);android.util.Log.i("BobPublish072","QA_IDENTITY "+(current==null?"missing":same?"equal":"changed"));if(!same)throw new IOException(NativeReadPilot070.HOLD);}'
assert s.count(a)==1;s=s.replace(a,b);p.write_text(s)
