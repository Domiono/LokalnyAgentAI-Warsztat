"""Independent exact synthetic evidence checks, no exported HMAC key."""
import sys,json,hashlib,re
from pathlib import Path
root=Path(sys.argv[1])/'gated'
def raw(n):return (root/n).read_text(encoding='utf-8')
def obj(n):return json.loads(raw(n))
def envelope(n):
 x=obj(n);assert set(x)=={'format','payload','mac'} and x['format']=='bob-checkpoint-auth/1' and re.fullmatch('[a-f0-9]{64}',x['mac'])
 r=x['payload'];assert r['phase']=='done' and len(r['steps'])==6 and all(s['status']=='verified' and s['attempts']==1 for s in r['steps'])
 return x
def digest(r):return hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
for mode,reason in [('delete','missing'),('rebound','changed')]:
 p='publication072-'+mode
 before=envelope(p+'-before.json');held=envelope(p+'-held.json');resumed=envelope(p+'-resumed.json')
 assert before==held==resumed
 old=obj(p+'-held-history.json');new=obj(p+'-resumed-history.json')
 assert new[:-1]==old and new[-1]['anchor']['kind']=='local_read_pilot070' and new[-1]['anchor']['receipt_sha']==digest(before['payload'])
 assert new[-1]['anchor']['status']=='verified' and 'Warunki: 2 spełnionych, 1 niespełnionych.' in new[-1]['content']
 t=raw(p+'-held.log');resume=raw(p+'-resume.log')
 assert 'QA_IDENTITY '+reason in t and 'QA_HELD' in t and 'QA_COMMITTED' not in t and t.count('QA_SOURCE_READ')==9
 assert resume.count('QA_IDENTITY equal')==3 and 'QA_COMMITTED' in resume and 'QA_SOURCE_READ' not in resume
p='publication072-queue'
before=envelope(p+'-before.json');owner=obj(p+'-owner.json');t=raw(p+'-held.log')
assert owner['pid_before']==owner['pid_after'] and owner['pid_before']>0 and owner['current'] is False and owner['queued'] is True
keys=['QA_READY','QA_STOP','QA_START','QA_CALLBACK current=false queued=true'];positions=[];owners=[]
for key in keys:
 i=t.index(key,positions[-1]+1 if positions else 0);positions.append(i);owners.append(re.search(r'owner=([a-f0-9]{32})',t[i:].splitlines()[0]).group(1))
assert positions==owner['marker_order'] and len(set(owners))==1 and owner['owner']==owners[0]
assert 'QA_IDENTITY' not in t and 'QA_COMMITTED' not in t and t.count('QA_SOURCE_READ')==9
old=obj(p+'-held-history.json');new=obj(p+'-fresh-history.json')
assert new[:len(old)]==old and len(new)==len(old)+3
assert new[len(old)]=={'role':'assistant','content':'Poprzednie zadanie nie ma zapisanej odpowiedzi. Nie potwierdzam jego wykonania.','anchor':{'kind':'interrupted_generation'}}
assert new[-2]['role']=='user' and new[-2]['content']=='Oblicz 10+2*3' and new[-1]['role']=='assistant' and '= 16' in new[-1]['content']
assert not any((r.get('anchor') or {}).get('receipt_sha')==digest(before['payload']) for r in new[len(old):])
print(json.dumps({'status':'PASS_EXACT_NATIVE_PUBLICATION_PROOF','delete_held_resume_exact':True,'provider_visible_change_held_resume_exact':True,'queue_owner_same_pid_activity':True,'historical_receipts_equal':True,'no_extra_reads_on_resume':True,'no_hmac_key_exported':True,'same_id_content_freshness_not_asserted':True},sort_keys=True))
