"""Disposable QA only: actual native pilot run, second old scope forced local for boundary.
No production logic replacement; only verified first-step delay and mode observations.
"""
import os,sys,pathlib
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1'
p=pathlib.Path(sys.argv[1])/'src/pl/localagent/ai/MainActivity.java';s=p.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
replace('private TurnCeiling071.Mode nextCeiling071=', 'private int qaNativeStarts071=0;\n    private TurnCeiling071.Mode nextCeiling071=')
replace('nativePilotRun070(state,folder,new JSONArray(chatHistory.toString()),state.load());','''if(++qaNativeStarts071==2){
                                    try(TurnCeiling071.Scope qaScope=TurnCeiling071.enter(TurnCeiling071.Mode.LOCAL_ONLY)){nativePilotRun070(state,folder,new JSONArray(chatHistory.toString()),state.load());}
                                }else nativePilotRun070(state,folder,new JSONArray(chatHistory.toString()),state.load());''')
replace('event->ui(()->{if(pilotStop070==stop)showChatStatus("Lokalny krok "+event.get("id")+" · "+event.get("event"));})','''event->{ui(()->{if(pilotStop070==stop)showChatStatus("Lokalny krok "+event.get("id")+" · "+event.get("event"));});if("s1".equals(event.get("id"))&&"verified".equals(event.get("event"))){android.util.Log.i("BobCeiling071","QA_PILOT_FIRST_VERIFIED "+TurnCeiling071.current());long qaDeadline=android.os.SystemClock.elapsedRealtime()+120000L;while(!stop.get()&&android.os.SystemClock.elapsedRealtime()<qaDeadline){Thread.sleep(50);}if(!stop.get()){android.util.Log.i("BobCeiling071","QA_QUEUE_DEADLINE_NO_STOP");throw new IOException("QA queue not observed before deadline");}}}''')
replace('if(next!=null){boolean widens=', 'if(next!=null){android.util.Log.i("BobCeiling071","QA_PILOT_CALLBACK old="+TurnCeiling071.current()+" next="+ceiling+" selected="+nextCeiling071);boolean widens=')
p.write_text(s)
