"""Fresh actual mixed State: table evidence + no-output choice + independent app/calc.
Test-only synthetic provider routed exclusively via loopback; no public traffic, model or subprocess.
"""
import json,tempfile,pathlib,sys,http.server,http.client,threading,socket
from urllib.parse import urlencode
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'bob-python'))
import agent,gui,web_search,public_web,unfulfilled_goal073 as f,docx_program069 as doc
from goal_contract068 import digest
HOSTS=('metrics-a.example.org','metrics-b.example.com')
query='Mass Cedar 2027-03-19'
tables=[[['Station','Date','Mass (kg)'],['Cedar','2027-03-19','18.25']],[['Mass (kg)','Station','Date'],['17.50','Cedar','2027-03-19']]]
expected=[['html.duckduckgo.com','/html/?'+urlencode({'q':query})],*[ [h,'/synthetic-mass'] for h in HOSTS]]
trace=[]
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  h=self.headers.get('Host');assert not self.headers.get('Cookie') and not self.headers.get('Authorization')
  row=[h,self.path];trace.append(row);assert len(trace)<=3 and row==expected[len(trace)-1],(row,expected)
  if len(trace)==1:
   body='<html><body>'+''.join('<div class="result"><a class="result__a" href="https://'+x+'/synthetic-mass">Publiczny katalog pomiarów</a></div>' for x in HOSTS)+'</body></html>'
  else:
   t=tables[len(trace)-2];body='<html><head><title>Katalog pomiarów</title></head><body><main><table>'+''.join('<tr>'+''.join(('<th scope="col">'+v+'</th>') if i==0 else ('<td>'+v+'</td>') for v in values)+'</tr>' for i,values in enumerate(t))+'</table></main></body></html>'
  raw=body.encode('utf-8');self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(raw)));self.send_header('Connection','close');self.end_headers();self.wfile.write(raw)
 def do_POST(self):raise AssertionError('no public writes')
 def log_message(self,*a):pass
# Exact numeric localhost only; avoid reverse DNS during server_bind and getaddrinfo
# during socket creation by accepting only literal 127.0.0.1 inside this owned test.
_fqdn=socket.getfqdn;socket.getfqdn=lambda name='':'127.0.0.1' if name=='127.0.0.1' else _fqdn(name)
allowed_port=None
def audit(event,args):
 if event=='socket.connect':assert args[1]==('127.0.0.1',allowed_port),('outside exact synthetic provider',event)
 if event=='socket.getaddrinfo':assert args[0]=='127.0.0.1' and args[1]==allowed_port,('unexpected DNS',event)
 if event in ('socket.gethostbyname','socket.gethostbyaddr','socket.getnameinfo','subprocess.Popen','os.system','os.exec','os.spawn'):raise AssertionError('unexpected network/process')
sys.addaudithook(audit)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);allowed_port=server.server_port
worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
class Pinned(http.client.HTTPConnection):
 def __init__(self,h,port):super().__init__('127.0.0.1',port,timeout=2);self.public=h
 def request(self,m,p,body=None,headers=None,*,encode_chunked=False):return super().request(m,p,body,headers={**(headers or {}),'Host':self.public},encode_chunked=encode_chunked)
web_search.PinnedHTTPS=public_web.PinnedHTTPS=lambda h,ip,timeout:Pinned(h,allowed_port)
web_search.pinned_ip=public_web.pinned_ip=lambda h:'93.184.216.34';gui.public_status=lambda:True
def raw(st):return st.chat.db.execute('SELECT m.id,m.role,m.content,m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id').fetchall()
def artifacts(st):return st.chat.db.execute('SELECT message_id,archive FROM chat_media WHERE archive IS NOT NULL').fetchall()
def view(st):return st.action('chat_history',{})['history'][-1].get('unmet_choice075')
def held(st,payload):
 before=raw(st);old=artifacts(st)
 try:st.action('chat_unmet_choice075',payload)
 except ValueError:return raw(st)==before and artifacts(st)==old
 raise AssertionError('stale choice accepted')
try:
 with tempfile.TemporaryDirectory(prefix='bob075-mixed-table-choice-') as td:
  p=pathlib.Path(td)/'scope';p.mkdir();(p/'neutral.txt').write_bytes(b'unchanged source');db=pathlib.Path(td)/'memo.sqlite'
  def reopen():return gui.State(agent.Workspace(p),agent.Memory(str(db)),gui.PhotoOnlyModel(),False)
  st=reopen()
  def send(q,mode='local_only'):return st.action('chat_send',{'text':q,'network_ceiling071':mode})
  g='Zrób model 3D rozbudowanej bramy z bocznymi ramami';follow='Chciałbym w niej pozostawić wolny środek.'
  assert send(g)['answer']==f.NOTICE;send(follow);v=view(st);assert v and v['state']=='choice'
  payload={'token':v['token'],'choice':'continue','confirmation':True,'draft':'','turn_epoch068':v['epoch']}
  q='Przeszukaj internet o '+query
  old=raw(st);assert 'nie wysyłam publicznych' in send(q)['answer'] and not trace and raw(st)[:len(old)]==old and held(st,payload)
  old=raw(st);first=send(q,'legacy');assert trace==expected and 'Jawne nagłówki kolumn' in first['answer'],(trace,first['answer']);a=st.chat.last_anchor();assert a['sources']==['https://'+h+'/synthetic-mass' for h in HOSTS] and raw(st)[:len(old)]==old
  for i,s in enumerate(a['read_sources']):assert s['table_capture']['tables']==[tables[i]] and s['table_capture']['header_scope075']==[1]
  old=raw(st);comp=send('Czy zrodla S1 i S2 mowia to samo?');assert trace==expected and 'Różne zadeklarowane wartości: „Mass (kg)”' in comp['answer'] and '[S1] Tabela 1, wiersz 2, kolumna 3: „18.25”' in comp['answer'] and '[S2] Tabela 1, wiersz 2, kolumna 1: „17.50”' in comp['answer']
  assert raw(st)[:len(old)]==old and held(st,payload);table_rows=raw(st)
  st.m.db.close();st=reopen();assert raw(st)==table_rows and trace==expected and held(st,payload)
  g2='Zrób model 3D ozdobnej platformy z gankiem';f2='Niech w środku będzie pusta przestrzeń.'
  send(g2);send(f2);v=view(st);assert v and v['state']=='choice' and v['goal']==g2
  data={'token':v['token'],'choice':'discard','confirmation':True,'draft':'','turn_epoch068':v['epoch']}
  old=raw(st);st.action('chat_unmet_choice075',data);new=raw(st);assert new[:-1]==old[:-1] and new[-1][:-1]==old[-1][:-1] and new[:len(table_rows)]==table_rows
  assert held(st,data) and trace==expected
  st.m.db.close();st=reopen();assert raw(st)==new and view(st)['state']=='discarded'
  assert send('Kontynuuj')['answer']==f.MISSING
  send('Przygotuj czytnik dokumentów DOCX na Androida');anchor=st.chat.last_anchor();assert anchor['kind']=='docx_program069' and anchor['build_state']=='source_ready'
  art=artifacts(st);assert len(art)==1 and doc.verified_archive(st.chat,anchor)==art[0][1]
  send('Ile wynosi 13 razy 7?');assert st.chat.last_anchor()['exact_n067']=='91' and artifacts(st)==art
  assert trace==expected and raw(st)[:len(table_rows)]==table_rows and (p/'neutral.txt').read_bytes()==b'unchanged source'
  print(json.dumps({'status':'PASS_ACTUAL_MIXED_TABLE_CHOICE_DOCX_CALC075','exact_synthetic_gets':trace,'different_mass_values':['18.25','17.50'],'old_choice_retired_on_new_scope':True,'local_turn_zero_get':True,'comparison_zero_extra_get':True,'table_history_preserved':True,'later_choice_discard':True,'restart_count':2,'docx_source_only':True,'calc':91,'project_unchanged':True,'model_inference':False},ensure_ascii=False,indent=2))
  st.m.db.close()
finally:server.shutdown();server.server_close();worker.join(timeout=5);assert not worker.is_alive()
