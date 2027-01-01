"""QA-only disposable copy instrumentation; no product injection shipped."""
import os
from pathlib import Path
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1'
mode=os.environ['BOB_READ_FOREGROUND071_MODE'];assert mode=='gated'
p=Path('bob-android/src/pl/localagent/ai/MainActivity.java');s=p.read_text()
owner='    private volatile java.util.concurrent.atomic.AtomicBoolean pilotStop070;'
assert s.count(owner)==1
s=s.replace(owner,owner+'\n    private final String qaForegroundOwner071=java.util.UUID.randomUUID().toString().replace(\"-\",\"\");')
a='event->ui(()->{if(pilotStop070==stop)showChatStatus("Lokalny krok "+event.get("id")+" · "+event.get("event"));})'
b='event->{android.util.Log.i("BobReadForeground071","QA_STEP "+event.get("id")+" "+event.get("event")+" "+event.get("attempt")+" owner="+qaForegroundOwner071);ui(()->{if(pilotStop070==stop)showChatStatus("Lokalny krok "+event.get("id")+" · "+event.get("event"));});if("s1".equals(event.get("id"))&&"verified".equals(event.get("event"))){android.util.Log.i("BobReadForeground071","QA_DELAY_BEGIN owner="+qaForegroundOwner071);Thread.sleep(30000);android.util.Log.i("BobReadForeground071","QA_DELAY_END owner="+qaForegroundOwner071);}}'
st='boolean returning=appHidden;appHidden=false;criticalMemory=false;'
sp='super.onStop();'+('nativeReadForeground071.revoke();' if mode=='gated' else '')+'resetBrowserReview071();programEpoch070++;appHidden=true;'
for old,new in ((a,b),(st,st+'android.util.Log.i("BobReadForeground071","QA_START owner="+qaForegroundOwner071);'),(sp,sp+'android.util.Log.i("BobReadForeground071","QA_STOP owner="+qaForegroundOwner071);')):
 assert s.count(old)==1,old
 s=s.replace(old,new)
q='pilotNext070=next;pilotNextCeiling071=TurnCeiling071.current();pilotStop070.set(true);'
assert s.count(q)==1
s=s.replace(q,q+'android.util.Log.i("BobReadForeground071","QA_QUEUED owner="+qaForegroundOwner071);')
q='if(pilotStop070!=stop)return;pilotStop070=null;activeGoalStop068=null;busy=false;researchStopButton.setVisibility(View.GONE);'
assert s.count(q)==1
s=s.replace(q,'android.util.Log.i("BobReadForeground071","QA_CALLBACK owner="+qaForegroundOwner071+" current="+nativeReadForeground071.current(foregroundTicket,appHidden)+" queued="+(pilotNext070!=null));'+q)
p.write_text(s)
