"""Deterministic bounded everyday SI conversions, no model or network."""
import re
from decimal import Decimal,localcontext,ROUND_HALF_EVEN
from natural_chat import fold
D=Decimal
GROUPS={
 'length':{'mm':'0.001','cm':'0.01','m':'1','km':'1000'},
 'area':{'mm2':'0.000001','cm2':'0.0001','m2':'1','km2':'1000000','ha':'10000'},
 'volume':{'ml':'0.001','l':'1','m3':'1000','cm3':'0.001'},
 'mass':{'mg':'0.001','g':'1','kg':'1000','t':'1000000'},
 'pressure':{'pa':'1','kpa':'1000','mpa':'1000000','millipa':'0.001','bar':'100000'},
 'power':{'w':'1','kw':'1000','mw':'1000000','milliw':'0.001'},
 'speed':{'m/s':'1','km/h':'1000/3600'},
 'flow':{'l/min':'1','l/h':'1/60','m3/h':'1000/60'},
 'time':{'s':'1','min':'60','h':'3600','d':'86400'},
 'temperature':{'°c':'1','°f':'1','k':'1'}}
LABEL={'mm2':'mm²','cm2':'cm²','m2':'m²','km2':'km²','m3':'m³','cm3':'cm³','m3/h':'m³/h','pa':'Pa','kpa':'kPa','mpa':'MPa','w':'W','kw':'kW','mw':'MW','millipa':'mPa','milliw':'mW','°c':'°C','°f':'°F','k':'K'}
def factor(s):
 parts=s.split('/');return D(parts[0]),D(parts[1]) if len(parts)==2 else D(1)
def run(text):
 if not isinstance(text,str) or len(text)>140:return None
 text=re.sub(r'(?<![A-Za-z])mPa(?![A-Za-z])','millipa',text);text=re.sub(r'(?<![A-Za-z])mW(?![A-Za-z])','milliw',text)
 if re.search(r'(?<![A-Za-z])ML(?![A-Za-z])',text):return None
 t=re.sub(r'\s+',' ',fold(text)).rstrip(' ?!');m=re.fullmatch(r'(?:przelicz|zamien|ile to) (-?\d{1,9}(?:[.,]\d{1,6})?) ([a-z0-9°/]+) (?:na|w) ([a-z0-9°/]+)',t)
 if not m:return None
 q,a,b=m.groups();x=D(q.replace(',','.'));group=next((k for k,v in GROUPS.items() if a in v),None)
 if group is None:return None
 if b not in GROUPS[group]:return "Nie można przeliczyć jednostek różnych wielkości." if any(b in v for v in GROUPS.values()) else None
 with localcontext() as ctx:
  ctx.prec=34;rounded=False
  if group=='temperature':
   kel=x+D('273.15') if a=='°c' else (x-D(32))*D(5)/D(9)+D('273.15') if a=='°f' else x
   if kel<0:return 'Temperatura poniżej zera absolutnego jest nieprawidłowa.'
   y=kel-D('273.15') if b=='°c' else (kel-D('273.15'))*D(9)/D(5)+D(32) if b=='°f' else kel
  else:
   an,ad=factor(GROUPS[group][a]);bn,bd=factor(GROUPS[group][b]);y=x*an*bd/(ad*bn)
  rounded=y!=y.quantize(D('0.000000001'),rounding=ROUND_HALF_EVEN);v=y.quantize(D('0.000000001'),rounding=ROUND_HALF_EVEN)
  def fmt(v):return (format(v,'f').rstrip('0').rstrip('.') if '.' in format(v,'f') else format(v,'f')).replace('.',',') if v else '0'
  return f'{fmt(x)} {LABEL.get(a,a)} = {fmt(v)} {LABEL.get(b,b)}'+(' (zaokrąglono do 9 miejsc po przecinku)' if rounded else '')+'.'
