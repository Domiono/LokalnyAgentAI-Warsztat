"""Rebuilt 070 synthetic public-evidence experiment. No network authority."""
import hashlib,hmac,json
from dataclasses import dataclass
import evidence_blocks as eb
import public_web
from research_checks059 import _measure
DOMAIN=b'BobAI/public-evidence070/recovery1\x00'; TTL_MS=600_000

def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')
def digest(v):return hashlib.sha256(canonical(v)).hexdigest()
def require(ok):
 if not ok:raise ValueError('unverified public evidence')
def mac(key,v):
 require(type(key)is bytes and len(key)>=32);return hmac.new(key,DOMAIN+canonical(v),hashlib.sha256).hexdigest()
@dataclass(frozen=True)
class CaptureAuthority:
 scope:str;question:str;topic:str;urls:tuple;accepted:bool=False
@dataclass(frozen=True)
class Capture:
 requested_url:str;final_url:str;raw:bytes
@dataclass(frozen=True)
class ReuseAuthority:
 scope:str;topic:str;question:str;receipt_id:str;fresh:bool;accepted:bool=False
class Complete(eb.Collector):
 def __init__(self):super().__init__(body_only=True)
 def handle_starttag(self,tag,attrs):
  require(len(set(k for k,_ in attrs))==len(attrs))
  if tag=='title':attrs=attrs+[('hidden','')]
  super().handle_starttag(tag,attrs)
 def flush(self):
  if not self.buf:return
  text=eb.clean(''.join(self.buf));truncated,self.truncated=self.truncated,False;self.buf=[];self.buf_size=0
  target=self.main_rows if self.main else self.rows
  if not truncated and 3<=len(text)<=340 and text not in target and len(target)<300:target.append(text)
def body(raw,url):
 require(type(raw)is bytes and 0<len(raw)<=2*1024*1024)
 p=Complete();p.feed(eb.page_charset059.decode(raw,'text/html'));p.close();p.flush()
 actual=public_web.extract(raw,url,'text/html').get('actual_body069',[])
 return [r for r in p.main_rows or p.rows if r in actual][:24]
def capture(key,authority,observations,now_ms):
 require(type(authority)is CaptureAuthority and authority.accepted is True)
 require(all(type(s)is str and 0<len(s)<=600 for s in (authority.scope,authority.question,authority.topic)))
 require(type(now_ms)is int and now_ms>=0 and 1<=len(observations)<=3)
 require(type(authority.urls)is tuple and 1<=len(authority.urls)<=3 and len(set(authority.urls))==len(authority.urls))
 sources=[]
 for o in observations:
  require(type(o)is Capture and o.requested_url==o.final_url and o.final_url in authority.urls);public_web.validate(o.final_url)
  require(not any(s['url']==o.final_url for s in sources));rows=body(o.raw,o.final_url);require(bool(rows))
  source={'url':o.final_url,'raw_sha':hashlib.sha256(o.raw).hexdigest(),'rows':rows};source['origin_sha']=digest({k:source[k] for k in ('url','raw_sha')});sources.append(source)
 e={'version':1,'scope':authority.scope,'topic_sha':digest(authority.topic),'capture_question_sha':digest(authority.question),'captured_ms':now_ms,'expires_ms':now_ms+TTL_MS,'sources':sources};require(len(canonical(e))<=60000)
 return {'body':e,'mac':mac(key,e)}
def span(receipt,source,row,start,end):
 require(all(type(x)is int for x in (source,row,start,end)) and min(source,row,start)>=0)
 sources=receipt['body']['sources'];require(source<len(sources));s=sources[source];require(row<len(s['rows']));text=s['rows'][row];require(start<end<=len(text))
 return {'source':source,'row':row,'start':start,'end':end,'body_sha':digest({'url':s['url'],'row':row,'body':text}),'span_sha':digest(text[start:end]),'origin_sha':s['origin_sha']}
def reuse(key,authority,receipt,selections,now_ms):
 require(type(authority)is ReuseAuthority and authority.accepted is True and authority.fresh is False)
 require(all(type(s)is str and 0<len(s)<=600 for s in (authority.scope,authority.topic,authority.question)))
 require(type(receipt)is dict and set(receipt)=={'body','mac'} and len(canonical(receipt))<=61000)
 e=receipt['body'];require(type(e)is dict and type(receipt['mac'])is str and hmac.compare_digest(receipt['mac'],mac(key,e)))
 require(authority.receipt_id==digest(receipt) and e['version']==1 and e['scope']==authority.scope and e['topic_sha']==digest(authority.topic))
 require(type(now_ms)is int and e['captured_ms']<=now_ms<e['expires_ms'] and e['expires_ms']-e['captured_ms']==TTL_MS)
 require(type(selections)is list and 1<=len(selections)<=6);items=[];keys=set()
 for r in selections:
  require(type(r)is dict and set(r)=={'source','row','start','end','body_sha','span_sha','origin_sha'})
  idx=tuple(r[k] for k in ('source','row','start','end'));require(all(type(x)is int and x>=0 for x in idx) and idx not in keys)
  require(r==span(receipt,*idx));keys.add(idx);s=e['sources'][r['source']];items.append({'ref':r,'url':s['url'],'context':s['rows'][r['row']]})
 groups={}
 for si,s in enumerate(e['sources']):
  for ri,row in enumerate(s['rows']):
   m=_measure(row)
   if m:k,value,label=m;groups.setdefault(k,[]).append((si,ri,value,label))
 conflicts=[]
 for rows in groups.values():
  for i,a in enumerate(rows):
   for b in rows[i+1:]:
    if a[0]!=b[0] and a[2]!=b[2]:conflicts.append([{'source':x[0],'row':x[1],'url':e['sources'][x[0]]['url'],'context':e['sources'][x[0]]['rows'][x[1]]} for x in (a,b)])
 return {'observation':'historical_conflict' if conflicts else 'historical_capture_only','truth_verified':False,'receipt_id':authority.receipt_id,'question_sha':digest(authority.question),'items':items,'conflicts':conflicts[:24]}
PUBLIC_READ={'id':'public_research','effect':'public_read','available':False}
