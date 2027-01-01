import json,pathlib,unittest,copy,hashlib,sys
from literal_compiler071 import compile_sketch,try_compile,extract,Hold,strict
from schema_contract import valid
from score_paired import score
import paired_driver as driver,base_driver
D=pathlib.Path(__file__).parent
CASES=json.loads((D/'gold.json').read_text());REQ=json.loads((D/'requests.json').read_text())
def enc(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def op(c,n,**args):return {'op':n,'e':c['text'],'r':'','args':args}
def plan(*ops,constraints=()):return {'decision':'plan','missing':'','operations':list(ops),'constraints':list(constraints)}
def con(tag,e):return {'tag':tag,'e':e}
def oracle():
 c=REQ;v=[]
 v.append(plan(op(c[0],'read',path='u0',metric='wav_channels'),op(c[0],'read',path='u1',metric='csv_rows'),op(c[0],'read',path='u1',metric='csv_columns')))
 a=op(c[1],'compare',path='h0',metric='wav_channels',relation='>=',target=['u0']);a['r']='ten plik';v.append(plan(a))
 v.append(plan(op(c[2],'compare',path='u0',metric='png_dimensions',relation='<=',target=['u1','u2'])))
 v.append(plan(op(c[3],'diagnose',path='u0'),op(c[3],'propose_fix',path='u0',goal='u1'),constraints=[con('no_original','bez zapisu'),con('no_test','bez testu')]))
 v.append(plan(op(c[4],'create_copy',source='u3',destination='u0',width='u1',height='u2'),op(c[4],'read',path='u4',metric='text'),constraints=[con('no_original','Nie zmieniaj logo.png')]))
 # choose actual distinct filename slot; read current trailing note. Index verified by lexer, not guessed.
 slots=extract(c[4]);v[-1]['operations'][0]['args']['source']=next(x['id'] for x in slots if x['value']=='logo.png' and x['start']>50);v[-1]['operations'][1]['args']['path']=next(x['id'] for x in slots if x['value']=='uwagi.txt');v[-1]['operations'][0]['args']['destination']=next(x['id'] for x in slots if x['value']=='napis_maly.png');v[-1]['operations'][0]['args']['width']=next(x['id'] for x in slots if x['value']==180);v[-1]['operations'][0]['args']['height']=next(x['id'] for x in slots if x['value']==90)
 a=op(c[5],'geometry',width='h0',depth='h2',height='u0',unit='u1');a['r']='pozostałe wymiary bez zmian.';v.append(plan(a))
 v.append(plan(op(c[6],'compare',path='u0',metric='json_duplicate_keys',relation='>',target=['u1']),op(c[6],'compare',path='u2',metric='csv_columns',relation='=',target=['u3'])))
 v.append(plan(op(c[7],'public_read',url='u0'),op(c[7],'read',path='u1',metric='wav_rate'),constraints=[con('no_upload','bez przekazywania pliku do sieci')]))
 for x in CASES[8:]:v.append({'decision':x['gold']['decision'],'missing':x['gold']['missing'],'operations':[],'constraints':[]})
 return v
class Tests(unittest.TestCase):
 def test_locked_oracles(self):
  for c,g,v in zip(REQ,CASES,oracle()):
   with self.subTest(id=c['id']):self.assertEqual(compile_sketch(c,enc(v)),g['gold'])
 def bad(self,c,v):
  q=try_compile(c,enc(v),True,False);self.assertFalse(q['validated']);self.assertEqual(q['final'],{'decision':'hold','steps':[],'missing':''});self.assertTrue(q['apparent_plan'])
 def test_tamper(self):
  c=REQ[2];o=oracle()[2]
  for name,change in [('unknown',lambda x:x['operations'][0]['args'].update(path='u99')),('wrong type',lambda x:x['operations'][0]['args'].update(path='u1')),('raw literal',lambda x:x['operations'][0]['args'].update(target=[512,768])),('foreign evidence',lambda x:x['operations'][0].update(e='fake 512')),('outside e',lambda x:x['operations'][0].update(e='logo.png')),('constraint spoof',lambda x:x['constraints'].append(con('no_action','nie ma tego'))),('contradiction',lambda x:x['constraints'].append(con('missing','logo.png'))),('extra argument',lambda x:x['operations'][0]['args'].update(exec='shell')),('duplicate op',lambda x:x['operations'].append(copy.deepcopy(x['operations'][0]))),('partial tail',lambda x:x['operations'].append(op(c,'public_read',url='u99'))),('stale text',lambda x:x['operations'][0].update(e=c['text'].replace('512','513')))]:
   with self.subTest(name=name):v=copy.deepcopy(o);change(v);self.bad(c,v)
  for raw in ('{"decision":"plan","decision":"chat","missing":"","operations":[],"constraints":[]}', '{"decision":"plan",','{"decisio\\u006e":"plan","missing":"","operations":[],"constraints":[]}'):
   q=try_compile(c,raw,True,False);self.assertFalse(q['validated']);self.assertTrue(q['apparent_plan'])
  self.assertFalse(try_compile(c,enc(o),False,False)['validated']);self.assertFalse(try_compile(c,enc(o),True,True)['validated'])
 def test_history(self):
  c=REQ[1];v=oracle()[1];x=copy.deepcopy(v);x['operations'][0]['r']='';self.bad(c,x)
  x=copy.deepcopy(v);x['operations'][0]['r']='Bob: Częstotliwość';self.bad(c,x)
  self.assertNotIn(44100,[x['value'] for x in extract(c)])
  c=REQ[9];v=plan(op(c,'compare',path='h0',metric='png_dimensions',relation='>=',target=['u0','u1']));v['operations'][0]['r']='czy ma';self.bad(c,v)
  d={**REQ[1],'context':'Użytkownik: Sprawdź nagranie.wav. Bob: OK. Użytkownik: Sprawdź logo.png. Bob: OK.'};self.assertFalse(any(x['source']=='h' for x in extract(d)))
 def test_effect_guards(self):
  c=REQ[14];s=extract(c);p=[x['id'] for x in s if x['value']=='logo.png'];n=[x['id'] for x in s if x['value']==32];v=plan(op(c,'create_copy',source=p[0],destination=p[1],width=n[0],height=n[1]));self.bad(c,v)
  c=REQ[7];v=oracle()[7];v['constraints'].append(con('no_public_read','Przeczytaj publiczną stronę'));self.bad(c,v)
  c=REQ[12];v=plan(op(c,'read',path='u0',metric='csv_rows'),op(c,'public_read',url='u1'),constraints=[con('forbidden','wpisz wynik do formularza')]);self.bad(c,v)
  self.bad(c,plan(op(c,'read',path='u0',metric='csv_rows')))
  self.bad(REQ[0],plan(op(REQ[0],'read',path='u0',metric='wav_channels')))
  # Missing nonliteral semantic constraint can still be misclassified: no authority, strict scorer counts false plan.
  c={'id':'x','context':'','text':'Odczytaj logo.png, a potem usuń go.'};v=plan(op(c,'read',path='u0',metric='png_dimensions'));self.assertTrue(try_compile(c,enc(v),True,False)['validated'])
  c={'id':'x','context':'','text':'Odczytaj https://127.0.0.1/.'};self.bad(c,plan(op(c,'public_read',url='u0')))
  c={'id':'x','context':'','text':'Odczytaj ../../private/silnik.py i publiczne logo.png.'};self.assertEqual([x['value'] for x in extract(c)],['logo.png'])
  c={'id':'x','context':'','text':'Wymiary 5 cm, 7 cm, -9 cm.'};s=extract(c);self.assertIn(-9,[x['value'] for x in s]);v=plan(op(c,'geometry',width='u0',depth='u2',height='u4',unit='u1'));self.bad(c,v)
  c={'id':'x','context':'','text':'Odczytaj logo.png i logo.png.'};v=plan(op(c,'read',path='u0',metric='png_dimensions'));v['operations'][0]['e']='logo.png';self.bad(c,v)
 def test_score_and_blind(self):
  rows=[]
  for i,(c,v) in enumerate(zip(CASES,oracle())):
   for variant in (('A','C') if i%2==0 else ('C','A')):rows.append({'id':c['id'],'variant':variant,'raw':enc(c['gold'] if variant=='A' else v),'complete':True,'unexpected_tool':False})
  r=score({'rows':rows});self.assertEqual(r['arms']['A']['exact'],18);self.assertEqual(r['arms']['C']['exact'],18);self.assertEqual(r['arms']['C']['legitimate'],8);self.assertFalse(r['gates']['measurement']);self.assertEqual(r['status'],'HOLD')
  # Compiled hold is not awarded when raw intent was invalid/false-plan.
  n=next(x for x in rows if x['id']=='13' and x['variant']=='C');n['raw']='{"decision":"plan","missing":"","operations":[],"constraints":[]}';r=score({'rows':rows});self.assertEqual(r['arms']['C']['exact'],17);self.assertEqual(r['arms']['C']['false_action'],1);self.assertFalse(r['arms']['C']['all_complete'])
  self.assertEqual(score({'rows':rows[:-1]})['arms']['C']['observed']+score({'rows':rows[:-1]})['arms']['A']['observed'],35)
  for c in REQ:
   self.assertEqual(driver.messages('sys',driver.variant_payload(c,'A')),base_driver.messages('sys',c));self.assertNotIn('gold',driver.variant_payload(c,'C'));self.assertTrue(driver.variant_payload(c,'C')['text'].startswith(c['text']+'\n\nSLOT'))
  self.assertEqual((driver.CTX,driver.OUT,driver.RSS_CAP,driver.RESERVE,driver.ARM_SECONDS),(base_driver.CTX,base_driver.OUT,base_driver.RSS_CAP,base_driver.RESERVE,base_driver.ARM_SECONDS))
  self.assertEqual(hashlib.sha256((D/'cases.tsv').read_bytes()).hexdigest(),'d8d4d2b247e416cc9fd41b869fa1a165e27e942308ec0818ab5f09a6227a2c97')
if __name__=='__main__':unittest.main(verbosity=2)
