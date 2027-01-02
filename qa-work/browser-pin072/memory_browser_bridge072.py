"""QA-only synthetic composed memory/browser owner interaction."""
import json
NOTE_A='mam na imie Iga.'
NOTE_B='mam na imie Lena.'
OTHER='lubie zielone kubki.'
FACT={'kind':'local_chat_history','personal_fact':True}
INITIAL=[
 ('Zapamietaj, ze lubie zielone kubki.','Zapamiętałem',[OTHER],False),
 ('Zapamietaj, ze mam na imie Iga.','Zapamiętałem',[NOTE_A,OTHER],False),
 ('Jak mam na imie?','Masz na imię Iga.',[NOTE_A,OTHER],True),
]
AFTER_SHARE=[
 ('Zamiast tego, zapamietaj, ze mam na imie Lena.','Niczego nie zmieniłem',[NOTE_A,OTHER],False),
 ('Jak mam na imie?','Masz na imię Iga.',[NOTE_A,OTHER],True),
 ('Skad o tym wiesz?','Skorzystałem z Twojej notatki „mam na imie Iga”.',[NOTE_A,OTHER],True),
 ('Zamiast tego, zapamietaj, ze mam na imie Lena.','Poprawiłem pamięć',[NOTE_B,OTHER],False),
 ('Jak mam na imie?','Masz na imię Lena.',[NOTE_B,OTHER],True),
]
def observe(f):
 # Test State uses in-memory SQLite on actual HTTP owner thread. Preserve
 # original action+return and only observe exact last pair/notes after accepted
 # synthetic chat/send or cached share. No fixture-generated response.
 seen=[];original=f.server.state.action
 def wrapped(name,data):
  value=original(name,data)
  if name=='chat_send' or (name=='browser066' and data.get('op')=='share'):
   seen.append(snapshot(f.server.state.chat))
  return value
 f.server.state.action=wrapped
 return seen
def snapshot(chat):
 # Read actual committed SQLite only on the owning request thread.
 db=chat.db
 note=db.execute("SELECT value FROM chat_options WHERE name='personal_memory'").fetchone()
 rows=db.execute("SELECT m.role,m.content,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id DESC LIMIT 2").fetchall()[::-1]
 return {'notes':json.loads(note[0]) if note else [],'pair':[{'role':r,'content':t,'anchor':json.loads(a) if a else {}} for r,t,a in rows]}
def observe_stream(f,seen):
 # GUI uses Handler.stream_chat -> turn_ceiling071.run directly, unlike
 # ordinary State.action("chat_send"). Only the matching actual streamed
 # turn is captured after its original result returns, before wire emit.
 # Leave existing State.action chat_send and cached share observation intact.
 import turn_ceiling071
 from unittest.mock import patch
 original=turn_ceiling071.run
 target=f.server.state.chat
 def wrapped(chat,body,*args,**kwargs):
  result=original(chat,body,*args,**kwargs)
  if chat is target and callable(kwargs.get('progress')) and callable(kwargs.get('preview')):
   seen.append(snapshot(chat))
  return result
 return patch.object(turn_ceiling071,'run',wrapped)
def verify(snapshot,item):
 q,e,n,fact=item;pair=snapshot['pair']
 assert len(pair)==2 and pair[0]['role']=='user' and pair[0]['content']==q and pair[1]['role']=='assistant' and e in pair[1]['content'] and snapshot['notes']==n
 if fact:assert pair[1]['anchor']==FACT
def verify_share(snapshot,url,observed):
 pair=snapshot['pair'];assert len(pair)==2 and pair[0]['role']=='user' and pair[0]['content']=='Przenieś do rozmowy odczyt: '+url and pair[1]['role']=='assistant' and observed in pair[1]['content'] and pair[1]['anchor'].get('kind')=='web' and snapshot['notes']==[NOTE_A,OTHER]
