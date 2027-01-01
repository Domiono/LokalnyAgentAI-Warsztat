"""Locked novel synthetic Polish goals. Actual existing search HTML and body reader via loopback sockets.
No external source, no invented model result, fixtures declare values solely for measurement.
"""
from dataclasses import dataclass
import copy,html,http.client,json,threading,unittest,urllib.parse
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from unittest.mock import patch
import public_web,web_search,research,current_research066,goal_public_research068 as legacy,typed_research071 as candidate,research_stop059
K=b'k'*32
C=candidate.Criterion
@dataclass(frozen=True)
class Case:
 id:str;question:str;criteria:tuple;pages:tuple;expected:tuple

def p(*rows):return '<html><body><main>'+''.join('<p>'+x+'</p>' for x in rows)+'</main></body></html>'
def filler(q):return [f'{q} omawiano w osobnym przewodniku, ale nie podano w nim konkretnej deklaracji.' for _ in range(3)]
def decoys(q):return tuple(p(x) for x in filler(q))
# Typed criteria are input from the synthetic host review, no expected value.
CASES=(
Case('R01','Ile wynosi limit pamięci narzędzia Boreal w MiB?',(C('limit','number','Limit pamięci narzędzia Boreal: ','.','MiB'),),decoys('Limit pamięci narzędzia Boreal w MiB')+(p('Limit pamięci narzędzia Boreal: 96 MiB.'),p('Limit pamięci narzędzia Boreal: 128 MiB.')),(('conflicting_declarations',('96 MiB','128 MiB')),)),
Case('R02','Jakie są tryby kopiowania bufora Arven?',(C('tryb','value','Tryby kopiowania bufora Arven: ','.'),),decoys('Tryby kopiowania bufora Arven')+(p('Tryby kopiowania bufora Arven: CopyOnWrite.'),p('Tryby kopiowania bufora Arven: CopyOnWrite.')),(('observed_declarations',('CopyOnWrite','CopyOnWrite')),)),
Case('R03','Jakie są wymagania Koral dotyczące pamięci i wersji?',(C('pamiec','number','Wymagania Koral dotyczące pamięci: ','.','MiB'),C('wersja','value','Wymagania Koral dotyczące wersji: ','.')),decoys('Wymagania Koral dotyczące pamięci i wersji')+(p('Wymagania Koral dotyczące pamięci: 64 MiB.'),p('Wymagania Koral dotyczące wersji: 2.4.0.')),(('single_publisher_domain',('64 MiB',)),('single_publisher_domain',('2.4.0',)))),
Case('R04','Ile wynosi opóźnienie Sferio w trybie offline?',(C('opoznienie','number','Opóźnienie Sferio w trybie offline: ','.','ms'),),(p('Opóźnienie Sferio w trybie offline: 8 ms.'),p('Opóźnienie Sferio w trybie offline: 8,0 ms.'),p('Opóźnienie Sferio w trybie offline: 16 ms.')),(('conflicting_declarations',('8 ms','8,0 ms','16 ms')),)),
Case('R05','Jaka jest postać wyjściowa Mirox?',(C('format','value','Postać wyjściowa Mirox: ','.'),),('<html><title>Postać wyjściowa Mirox: GLB.</title><main><p>Postać wyjściowa Mirox jest omawiana ogólnie w dokumentacji.</p><p hidden>Postać wyjściowa Mirox: GLB.</p><script>Postać wyjściowa Mirox: PLY.</script></main></html>',p('Postać wyjściowa Mirox: OBJ.')),(('single_publisher_domain',('OBJ',)),)),
Case('R06','Ile wątków obsługuje Vetra?',(C('watki','number','Wątków obsługuje Vetra: ','.','wątków'),),decoys('Wątków obsługuje Vetra')+(p(*(['Wątków obsługuje Vetra opisuje ten odrębny akapit o ogólnym zastosowaniu.']*1),*['Niezwiązany unikalny akapit dokumentacji nr '+str(i)+'.' for i in range(50)],'Wątków obsługuje Vetra: 12 wątków.'),),(('single_publisher_domain',('12 wątków',)),)),
Case('R07','Jakie są wymagania Lumo dotyczące pamięci?',(C('pamiec','number','Wymagania Lumo dotyczące pamięci: ','.','MiB'),),decoys('Wymagania Lumo dotyczące pamięci')+('<html><main><p>Wymagania Lumo dotyczące pamięci: nie podano wartości w tym dokumencie.</p><p hidden>Wymagania Lumo dotyczące pamięci: 900 MiB.</p></main></html>',),(('unknown',()),)),
Case('R08','Jaka jest aktualna wersja Nuvio?',(C('wersja','value','Aktualna wersja Nuvio: ','.'),),(p('Aktualna wersja Nuvio: 3.2.1.'),p('Aktualna wersja Nuvio: 3.3.0.')),(('conflicting_declarations',('3.2.1','3.3.0')),)),
)
class Fixture(BaseHTTPRequestHandler):
 def do_GET(self):
  host=self.headers.get('Host');self.server.trace.append((host,self.path));case=self.server.case
  if host==web_search.HOST:
   if self.server.fail_search:self.send_error(403);return
   q=urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get('q',[''])[0];assert q==self.server.expected_query, (q,self.server.expected_query)
   # Actual legacy public search parser consumes HTML, with deliberately
   # misleading snippets (never evidence). Unknown public names are fixtures.
   out=[]
   for i in range(len(case.pages)):
    u=f'https://{case.id.lower()}-{i+1}.example.org/docs';out.append(f'<a class="result__a" href="{u}">Dokumentacja {i+1}</a><a class="result__snippet" href="{u}">{html.escape(case.question)} 777 MiB fake snippet</a>')
   raw=(''.join(out)).encode()
  else:
   assert self.path=='/docs' and host.startswith(case.id.lower()+'-') and host.endswith('.example.org'),(host,self.path)
   i=int(host.split('.')[0].split('-')[1])-1;assert 0<=i<len(case.pages);raw=case.pages[i].encode()
   if self.server.redirect and i==0:self.send_response(302);self.send_header('Location','https://outside.example.org/escape');self.end_headers();return
  self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
 def log_message(self,*a):pass
class Transport(http.client.HTTPConnection):
 def __init__(self,host,port,timeout):super().__init__('127.0.0.1',port,timeout=timeout);self.approved=host
 def request(self,m,p,body=None,headers=None,*,encode_chunked=False):return super().request(m,p,body,headers={**(headers or {}),'Host':self.approved},encode_chunked=encode_chunked)
class Test(unittest.TestCase):
 def setUp(self):
  self.server=ThreadingHTTPServer(('127.0.0.1',0),Fixture);self.server.trace=[];self.server.fail_search=False;self.server.redirect=False;self.t=threading.Thread(target=self.server.serve_forever,daemon=True);self.t.start()
  hook=lambda h,ip,timeout:Transport(h,self.server.server_port,timeout)
  self.a=patch.multiple(public_web,PinnedHTTPS=hook,pinned_ip=lambda h:'93.184.216.34');self.b=patch.multiple(web_search,PinnedHTTPS=hook,pinned_ip=lambda h:'93.184.216.34',specialized=lambda *a:(_ for _ in ()).throw(ValueError('no external fallback in locked fixture')));self.a.start();self.b.start()
  self.now=1000;self.active=True
 def tearDown(self):self.a.stop();self.b.stop();self.server.shutdown();self.server.server_close();self.t.join()
 def goal(self,c):
  q=current_research066.request(c.question);route='current' if q else 'natural';q=q or research.query(c.question);self.assertTrue(legacy.authorized(c.question,q,route));return candidate.Goal('test-scope',c.question,q,route,c.criteria,True)
 def use(self,c):
  goal=self.goal(c);self.server.case=c;self.server.expected_query=candidate.record(goal)['query'];self.server.trace=[];review=candidate.Review(K,goal,lambda sha:self.active and sha==candidate.digest(candidate.record(goal)),enabled=True,now=lambda:self.now);return goal,review
 def test_locked_eight_baseline_candidate(self):
  metrics=[]
  for c in CASES:
   with self.subTest(c=c.id):
    g,r=self.use(c);answer,anchor=legacy.run(g.question,g.query,g.route);b=anchor[legacy.KEY]['verified_read'];old_trace=list(self.server.trace);old_values=[v for s in anchor.get('read_sources',[]) for v in s.get('excerpts',[])];expected_rows={v for criterion in c.expected for v in criterion[1]};old_found={v for v in expected_rows if any(v in row for row in old_values)}
    g,r=self.use(c);plan=r.preview();self.assertEqual(self.server.trace,[]);receipt=r.run(plan['token'],plan['plan_sha'],explicit_event=True);body=receipt['body'];self.assertTrue(candidate.verify(K,g,receipt,self.now));self.assertFalse(body['truth_verified']);self.assertFalse(body['current_verified']);self.assertFalse(body['complete_answer_verified']);self.assertEqual([(x['state'],tuple(v['value'] for v in x['evidence'])) for x in body['criteria']],list(c.expected));self.assertEqual(len([v for h,v in self.server.trace if h==web_search.HOST]),1);self.assertEqual(len(self.server.trace),1+len(c.pages));self.assertNotIn('777 MiB',json.dumps(body,ensure_ascii=False));self.assertNotIn('900 MiB',json.dumps(body,ensure_ascii=False));
    metrics.append({'id':c.id,'legacy_status':b['status'],'legacy_state':b['evidence']['comparison']['state'],'legacy_retained':len(anchor.get('read_sources',[])),'legacy_actual_gets':len(old_trace)-1,'legacy_expected_value_coverage':len(old_found),'expected_unique_values':len(expected_rows),'new_actual_gets':len(self.server.trace)-1,'new_criteria_states':[x['state'] for x in body['criteria']]})
  print('LOCKED_METRICS='+json.dumps(metrics,ensure_ascii=False))
 def test_no_authority_no_retry_stale_and_tamper(self):
  c=CASES[0];g,r=self.use(c);p=r.preview();self.assertRaises(ValueError,r.run,p['token'],p['plan_sha'],explicit_event=False);self.assertEqual(self.server.trace,[]);self.active=False;self.assertRaises(ValueError,r.run,p['token'],p['plan_sha'],explicit_event=True);self.assertEqual(self.server.trace,[])
  self.active=True;g,r=self.use(c);p=r.preview();self.server.fail_search=True;result=r.run(p['token'],p['plan_sha'],explicit_event=True);self.assertEqual(result['body']['search_state'],'unavailable');self.assertEqual(result['body']['criteria'][0]['state'],'unknown');self.assertEqual(len(self.server.trace),1);self.assertEqual(result['body']['next_step']['kind'],'new_explicit_goal_required');self.assertRaises(ValueError,r.run,p['token'],p['plan_sha'],explicit_event=True);self.assertEqual(len(self.server.trace),1)
  self.server.fail_search=False;g,r=self.use(c);p=r.preview();self.server.redirect=True;result=r.run(p['token'],p['plan_sha'],explicit_event=True);self.assertEqual(result['body']['attempts'][0]['state'],'unavailable');self.assertFalse(any('outside' in x[0] for x in self.server.trace));bad=copy.deepcopy(result);bad['body']['criteria'][0]['evidence'][0]['context']='forged';self.assertRaises(ValueError,candidate.verify,K,g,bad,self.now)
  unsafe=candidate.Goal('x','Przeszukaj internet mój token', 'moj token','explicit',c.criteria,True);self.assertRaises(ValueError,candidate.Review,K,unsafe,lambda _:True,enabled=True)
if __name__=='__main__':unittest.main(verbosity=2)
