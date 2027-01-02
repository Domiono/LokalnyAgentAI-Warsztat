"""Actual authenticated local HTTP, no browser/DPAPI claim on Linux."""
import pathlib,tempfile,json,sqlite3,hashlib,zipfile,io,os
from contextlib import closing
from host077 import server,stop,api,H
import native_calc069 as calc
with tempfile.TemporaryDirectory() as td:
 p=pathlib.Path(td);root=p/'project';root.mkdir();(root/'keep.txt').write_text('unchanged');db=p/'memory.db';child,url=server(root,db)
 try:
  assert api(url,'chat_plan_accept077',{},False,True)[0]==403
  def send(text):
   code,raw=api(url,'chat_send',{'text':text,'network_ceiling071':'local_only'});assert code==200;return json.loads(raw)
  def media_count():
   with closing(sqlite3.connect(str(db))) as c:return c.execute('SELECT COUNT(*) FROM chat_media').fetchone()[0]
  def card(r):return r['history'][-1]['plan_accept077']
  a=send('Czy możesz zrobić kalkulator na Androida: ilosc razy stawka minus koszt?');first=card(a);assert not media_count()
  b=send('Co dalej?');now=card(b);assert now['goal']==first['goal'] and not media_count()
  def request(c,choice='source',draft=''):
   return api(url,'chat_plan_accept077',{'token':c['token'],'choice':choice,'confirmation':True,'draft':draft,'turn_epoch068':c['epoch']})
  assert request(first)[0]==400 and request(now,draft='nie wysłano')[0]==400 and not media_count()
  code,raw=request(now);r=json.loads(raw);assert code==200 and media_count()==1 and 'model_archive' not in r;receipt=r['history'][-1]['app_archive069'];assert receipt['state']=='source_ready'
  code,raw=api(url,'chat_app_archive069',{'id':receipt['id'],'apk':False});assert code==200 and raw==calc.source_archive('ilosc razy stawka minus koszt') and zipfile.ZipFile(io.BytesIO(raw)).testzip() is None
  assert request(now)[0]==400
  a=send('Czy możesz zrobić formularz na Androida: Regał tekst, Wysokość liczba?');old=card(a);before=media_count();code,_=request(old,'dismiss');assert code==200 and request(old)[0]==400 and media_count()==before
  a=send('Czy możesz zrobić minutnik na Androida: Suszenie 9 min?');old=card(a);stop(child);child=None
  child,url=server(root,db);code,raw=api(url,'chat_history',{});assert code==200 and 'plan_accept077' not in json.loads(raw)['history'][-1];assert request(old)[0]==400
  assert (root/'keep.txt').read_text()=='unchanged' and len(list(root.iterdir()))==1
  print('PASS actual authenticated HTTP source-only exact ZIP, no pre-click/archive, tokenless403, old/draft/replay/dismiss/restart held; source bytes '+str(len(calc.source_archive('ilosc razy stawka minus koszt')))+' sha '+hashlib.sha256(calc.source_archive('ilosc razy stawka minus koszt')).hexdigest())
 finally:stop(child)
