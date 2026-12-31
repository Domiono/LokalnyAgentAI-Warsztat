"""QA variant only: controlled pause timing after actual verified event."""
import os
from pathlib import Path
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1'
p=Path('bob-android/src/pl/localagent/ai/MainActivity.java');s=p.read_text()
a='event->ui(()->{if(pilotStop070==stop)showChatStatus("Lokalny krok "+event.get("id")+" · "+event.get("event"));})'
b='event->{ui(()->{if(pilotStop070==stop)showChatStatus("Lokalny krok "+event.get("id")+" · "+event.get("event"));});if("s1".equals(event.get("id"))&&"verified".equals(event.get("event")))Thread.sleep(15000);}'
assert s.count(a)==1
p.write_text(s.replace(a,b))
