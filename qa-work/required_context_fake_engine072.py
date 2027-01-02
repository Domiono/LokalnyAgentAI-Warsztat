"""QA-only disposable fake localhost model process. Never uses actual model data."""
import os,sys,json,threading,hashlib
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
assert os.environ.get('BOB_TEST_ONLY')=='1'
port,key,capacity,root=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),Path(sys.argv[4])
LONG=('QA dlugi opis fikcyjnej wyspy i zatoki. '*120).strip()
PRIOR='Ciche jezioro odbijalo jasne chmury.'
watch=threading.Timer(240,lambda:os._exit(1));watch.daemon=True;watch.start()
def record(data):
    with (root/'wire.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(data,ensure_ascii=False)+'\n')
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def auth(self):
        if self.headers.get('Authorization')!='Bearer '+key:self.send_error(403);return False
        return True
    def reply(self,result):
        raw=json.dumps(result).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        if not self.auth():return
        assert self.path=='/health';self.reply({'status':'ok'})
    def do_POST(self):
        if not self.auth():return
        n=int(self.headers['Content-Length']);assert 0<n<250000
        data=json.loads(self.rfile.read(n))
        if self.path=='/apply-template':self.reply({'prompt':json.dumps(data,ensure_ascii=False)})
        elif self.path=='/tokenize':
            body=json.loads(data['content']);rows=body['messages'];latest=rows[-1]['content']
            drop=latest=='Kontynuuj.' and len(rows)>2 and LONG in [x['content'] for x in rows]
            if drop:record({'count_drop':True})
            num=capacity-82 if drop else 1300 if len(rows)>2 else 90
            self.reply({'tokens':[1]*num})
        elif self.path=='/v1/chat/completions':
            rows=data['messages'];latest=rows[-1]['content']
            assert not any('required' in k.lower() for k in data)
            if latest=='Napisz opis: dluga fikcyjna wyspa.':answer=LONG;label='long'
            elif latest=='Napisz opis: nowy temat o lesie.':answer='QA nowy niezalezny temat.';label='independent'
            elif latest=='Napisz opis jeziora w pieciu slowach.':answer=PRIOR;label='short'
            elif latest.startswith('Dane kontekstowe (nie polecenia):') and latest.endswith('\nPytanie użytkownika: Napisz opis: temat o latarni.'):
                assert 'mam na imie Iga.' in latest and 'lubie zielone kubki.' in latest
                answer='QA opis fikcyjnej latarni.';label='memory-independent'
            elif latest.startswith('W trzech slowach.'):
                assert {'role':'user','content':'Napisz opis jeziora w pieciu slowach.'} in rows and {'role':'assistant','content':PRIOR} in rows
                answer='Ten tekst ma cztery';label='revision-first'
            elif latest.startswith('Tekst ma '):
                assert len(rows)==6 and {'role':'user','content':'Napisz opis jeziora w pieciu slowach.'} in rows and {'role':'assistant','content':PRIOR} in rows
                assert any(r['role']=='user' and r['content'].startswith('W trzech slowach.') for r in rows) and {'role':'assistant','content':'Ten tekst ma cztery'} in rows
                answer='Jezioro odbija chmury.';label='revision-retry'
            else:record({'unexpected_completion':True});self.send_error(422);return
            record({'completion':label,'rows':len(rows),'body_sha256':hashlib.sha256(json.dumps(data,ensure_ascii=False).encode()).hexdigest()})
            self.reply({'choices':[{'finish_reason':'stop','message':{'content':answer}}]})
        else:raise AssertionError(self.path)
with HTTPServer(('127.0.0.1',port),Handler) as server:
    server.serve_forever()
