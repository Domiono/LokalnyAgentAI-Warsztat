"""Bounded public GitHub directory listing; no raw code, cloning or credentials."""
import json,re,time
import public_web
from github_license057 import repo_check
from github_issues056 import REPO,HOST,CAP
CACHE={}
SEG=r'[A-Za-z0-9_.-]{1,80}'
PATH=SEG+r'(?:/'+SEG+r'){0,5}'
def safe(s):
 return bool(re.fullmatch(PATH,s) and all(x not in ('.','..') for x in s.split('/')) and not re.search(r'(?i)(?:^|/)(?:\.env(?:\.|$)|id_rsa|id_ed25519)|secret|credential|password|token|private[_-]?key',s))
def request(text):
 m=re.fullmatch(r'(?iu)(?:pokaż|pokaz|wyświetl|wyswietl|wymień|wymien)\s+(?:pliki|foldery|zawartość|zawartosc)\s+(?:w\s+)?repozytorium\s+'+REPO+r'(?:\s+w\s+folderze\s+('+PATH+r'))?[?!]?',text.strip())
 return (m[1],m[2] or '') if m else None
def parse(raw,repo,folder):
 if len(raw)>CAP:raise ValueError('limit')
 data=json.loads(raw)
 if not isinstance(data,list) or len(data)>1000:raise ValueError('not directory')
 rows=[];seen=set()
 for r in data:
  if not isinstance(r,dict):continue
  name,kind,p,size=r.get('name'),r.get('type'),r.get('path'),r.get('size')
  if not isinstance(name,str) or not re.fullmatch(SEG,name) or not safe(name) or p!=(folder+'/' if folder else '')+name or kind not in ('file','dir') or name in seen:continue
  if r.get('submodule_git_url') or r.get('target'):continue
  if type(size) is not int or size<0 or size>2**63-1:continue
  rows.append((kind,name,size));seen.add(name)
 rows.sort(key=lambda t:(t[0]!='dir',t[1].casefold(),t[1]))
 shown=rows[:20];answer=[f'GitHub — publiczna zawartość katalogu {repo}/{folder or "(główny)"} (domyślna gałąź).',f'Pokazuję {len(shown)} z {len(data)} zwróconych pozycji; filtry i limit 20. Nie pobrałem treści plików.']
 for kind,name,size in shown:answer.append(('Folder: '+name+'/') if kind=='dir' else (f'Plik: {name} ({size} B)'))
 answer.append('Źródło: https://github.com/'+repo)
 return '\n'.join(answer)
def run(repo,folder=''):
 repo_check(repo)
 if folder and not safe(folder):raise ValueError('invalid path')
 key=(repo.lower(),folder);now=time.monotonic();prior=CACHE.get(key)
 if prior and now-prior[0]<60:return prior[1]+'\nZapisany odczyt, bez ponownego łączenia.'
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request('GET','/repos/'+repo+'/contents'+('/'+folder if folder else ''),headers={'Accept':'application/vnd.github+json','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/0.58 public directory metadata'})
  r=conn.getresponse()
  if r.status==429 or r.status==403 and r.getheader('X-RateLimit-Remaining')=='0':public_web.record_rate_limit(HOST,r.getheader('Retry-After'))
  if r.status!=200 or not r.getheader('Content-Type','').lower().startswith('application/json') or r.getheader('Content-Encoding','identity').lower()!='identity':raise ValueError('response')
  answer=parse(r.read(CAP+1),repo,folder)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[key]=(time.monotonic(),answer);return answer
 finally:conn.close()
