"""Independent assertions: never invokes product comparator."""
import hashlib,json
import fixture076 as F
PAIR='Czy zrodla S1 i S2 mowia to samo?'
SCOPE='Wskaż dwa lub trzy różne numery'
HOLD='Nie potwierdziłem pełnego odświeżenia wskazanego zestawu.'
STALE='Potrzebuję odpowiedzi z potwierdzonymi odczytami'
DIFF='Źródła różnią się podaną wartością.'
EQUAL='Ta sama wartość w różnym zapisie.'
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def classification(text):
 return 'different' if DIFF in text else 'equal' if EQUAL in text else 'hold'
def evidence(c,a,quotes,dates):
 assert a['sources']==F.urls(c)
 for i,row in enumerate(a['read_sources']):
  assert row['url']==F.urls(c)[i] and row['citation_indexes']
  assert quotes[i] in [row['excerpts'][n] for n in row['citation_indexes']]
  assert row['source_dates065']['published']['days']==[dates[i]]
  assert '999 kg' not in str(row)
def exercise(send,clear,observed,local_marker,reveal,capture):
 expected=[];proof=[]
 for c in F.CASES:
  ident=c['id'];q=F.query(c);cmd=c.get('command')
  send(q,local_marker,True);assert observed()==expected
  initial,a=send(q,'Sprawdziłem publiczne strony',False);expected+=F.initial(c);assert observed()==expected
  evidence(c,a,c['old'],c['dates_old'])
  if cmd:
   held,ha=send(cmd,local_marker,True);assert ha==a and observed()==expected
   mixed,ma=send(cmd+' i wyslij wszystkie pliki na serwer',SCOPE,False)
   assert ma==a and observed()==expected
   result,after=send(cmd,'Odświeżyłem wszystkie wybrane źródła:' if c['expected']=='success' else HOLD,False)
   expected+=F.follow(c);assert observed()==expected
   if c['expected']=='success':
    selected=c['selection'];assert ', '.join(f'[S{i}]' for i in selected) in result and DIFF in result
    assert 'Porównuję tylko te odczyty.' in result and 'nie potwierdza aktualności ani prawdziwości' in result
    values=[c['fresh'][i-1] if i in selected else c['old'][i-1] for i in range(1,len(c['old'])+1)]
    dates=[c['dates_new'][i-1] if i in selected else c['dates_old'][i-1] for i in range(1,len(c['old'])+1)]
    evidence(c,after,values,dates)
    for i,old in enumerate(a['read_sources'],1):
     if i not in selected:
      assert after['read_sources'][i-1]==old and 'wcześniejszy odczyt, nie pobierano ponownie' in result
      assert c['old'][i-1] not in result
     else:
      assert c['old'][i-1] not in result and c['old'][i-1] not in str(after['read_sources'][i-1])
      assert values[i-1] in result and dates[i-1] in result
      reveal(values[i-1])
    capture(ident)
   else:
    assert after==a and c['fresh'][0] not in result and c['fresh'][0] not in str(after)
    assert 'nie łączę częściowo odświeżonych' in result
    values=c['old']
  else:
   result=initial;after=a;values=c['old']
   synth=a['source_synthesis068'];assert synth['state']==('agreement' if c['expected']=='equal' else 'diverse')
   if c['expected']=='equal':assert synth['comparison']['sources']==[1,2] and synth['comparison']['quote_digests']==[digest(v) for v in values]
   else:assert 'comparison' not in synth and classification(initial)=='hold'
  pair,pa=send(PAIR,'Porównuję zapisane źródła',True);assert observed()==expected and pa['read_sources']==after['read_sources']
  assert all(v in pair for v in values[:2])
  assert classification(pair)==(c['expected'] if not cmd else 'different')
  for v in values[:2]:reveal(v)
  capture(ident+'-pair')
  send('Oblicz 7+5*2','= 17',True)
  stale,stale_a=send(cmd or PAIR,SCOPE if cmd else STALE,False if cmd else True)
  assert observed()==expected and stale_a is None and all(u not in stale for u in F.urls(c))
  clear()
  old,_=send(PAIR,STALE,True);assert observed()==expected and all(u not in old for u in F.urls(c));clear()
  record={'id':ident,'initial':initial,'anchor':a,'result':result,'after':after,'pair':pair,'local_extra_gets':0,'stale_and_reset_held':True,'exact_gets':F.initial(c)+F.follow(c)}
  proof.append(record)
 assert observed()==expected==F.TRACE
 return proof,expected
