"""Independent novel typed goal functional verification, not natural-language inference."""
import sys,json,hashlib
from pathlib import Path
src=Path(sys.argv[1]).resolve();sys.path[:0]=[str(src/'bob-python'),str(src/'bob-python/tests')]
from flow_program_fixture070 import n,expr,cmp,select,goal
from test_flow_program070 import node_values
import flow_program070 as p
GOALS=[
 (goal('Rabaty i limit',[
 n('base','Kwota','0','10000'),n('percent','Rabat','0','100'),
 n('limit','Limit','0','10000'),expr('discount','base * percent / 100'),
 expr('net','base - discount'),cmp('fits','limit','net','gte'),select('status','fits','Mieści się','Za dużo')],
 [('discount','Rabat zł'),('net','Do zapłaty'),('status','Limit')]),
 [({'base':'128.5','percent':'12.5','limit':'115'},['16.0625','112.4375','Mieści się']),
  ({'base':'25.75','percent':'20','limit':'20'},['5.15','20.6','Za dużo'])]),
 (goal('Woda w zbiorniku',[n('litres','Pojemność','0','500'),n('used','Zużycie','0','500'),n('need','Minimum','0','500'),
 expr('remaining','litres - used'),cmp('ok','remaining','need','gte'),select('state','ok','Wystarczy','Uzupełnij')],[('remaining','Pozostalo'),('state','Ocena')]),
 [({'litres':'180.5','used':'42.5','need':'138'},['138','Wystarczy']),
  ({'litres':'180.5','used':'42.5','need':'138.01'},['138','Uzupełnij'])])
]
rows=[]
for g,tests in GOALS:
 raw=p.source_archive(g);assert p.source_goal(raw)==g and p.valid_archive(raw,p.anchor(raw,'source_ready'))
 for inp,expected in tests:
  got=node_values(raw,inp);actual=[x['value'] for x in got.get('rows',[])]
  row={'goal':g['title'],'source_sha256':hashlib.sha256(raw).hexdigest(),'input':inp,'expected':expected,'actual':actual,'passed':got.get('ok') is True and actual==expected};rows.append(row)
 assert node_values(raw,{})['ok'] is False
print(json.dumps(rows,ensure_ascii=False,indent=2)); assert all(x['passed'] for x in rows)
