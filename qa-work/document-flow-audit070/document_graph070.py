"""HOLD: audited, typed, bounded local document dataflow; no natural model authority."""
from pathlib import Path
import json,re,hashlib,io,zipfile,stat,unicodedata
ROOT=Path(__file__).parent
HERE=ROOT/'template'
ID=re.compile(r'[a-z][a-z0-9_]{0,20}')
class Hold(ValueError):pass
def need(b):
 if not b:raise Hold('Niepotwierdzony graf dokumentu.')
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def keys(o,*ks):return type(o)is dict and set(o)==set(ks)
def label(x,limit=80):
 need(type(x)is str and 1<=len(x)<=limit and x.strip()==x and all(not unicodedata.category(c).startswith("C") for c in x));return x
def literal(x):return label(x,160)
def compile_goal(g):
 need(keys(g,'platform','network','title','nodes','outputs') and g['platform']=='android' and g['network']=='none' and len(canonical(g))<=8192)
 label(g['title']);ns=g['nodes'];outs=g['outputs']
 need(type(ns)is list and 1<=len(ns)<=12 and type(outs)is list and 1<=len(outs)<=6)
 by={};types={};deps={};files=0;names=set()
 for n in ns:
  need(type(n)is dict and type(n.get('id'))is str and ID.fullmatch(n['id']) and n['id'] not in by)
  i=n['id'];op=n.get('op');d=[]
  if op=='file':
   fmt=n.get('format')
   need(keys(n,'id','op','label','format',*(['separator'] if fmt=='csv' else [])) and fmt in ('docx','text','csv'))
   name=label(n['label']);need(name.casefold() not in names);names.add(name.casefold());files+=1
   if fmt=='csv':need(n['separator'] in ('comma','semicolon','tab'))
   t='table' if fmt=='csv' else 'text'
  elif op=='lines':
   need(keys(n,'id','op','input'));t='lines';d=[n['input']];need(types.get(d[0])=='text')
  elif op=='filter_lines':
   need(keys(n,'id','op','input','literal','match','case_sensitive'));d=[n['input']];need(types.get(d[0])=='lines');literal(n['literal']);need(n['match'] in ('contains','equals') and type(n['case_sensitive'])is bool);t='lines'
  elif op=='where':
   need(keys(n,'id','op','input','column','literal','match','case_sensitive'));d=[n['input']];need(types.get(d[0])=='table');label(n['column'],128);literal(n['literal']);need(n['match'] in ('contains','equals') and type(n['case_sensitive'])is bool);t='table'
  elif op=='columns':
   need(keys(n,'id','op','input','columns'));d=[n['input']];need(types.get(d[0])=='table' and type(n['columns'])is list and 1<=len(n['columns'])<=16)
   names2=[label(x,128) for x in n['columns']];need(len({x.casefold() for x in names2})==len(names2));t='table'
  elif op=='take':
   need(keys(n,'id','op','input','limit'));d=[n['input']];t=types.get(d[0]);need(t in ('lines','table') and type(n['limit'])is int and 1<=n['limit']<=1000)
  elif op=='count':
   need(keys(n,'id','op','input'));d=[n['input']];need(types.get(d[0]) in ('lines','table'));t='number'
  elif op=='join':
   need(keys(n,'id','op','input','separator'));d=[n['input']];need(types.get(d[0])=='lines' and n['separator'] in ('newline','space'));t='text'
  else:raise Hold('Nieobsługiwana operacja.')
  by[i]=n;types[i]=t;deps[i]=d
 need(1<=files<=2)
 reached=set();refs=set();names=set()
 def visit(i):
  if i in reached:return
  reached.add(i)
  for d in deps[i]:visit(d)
 for o in outs:
  need(keys(o,'ref','label','export') and type(o['ref'])is str and o['ref'] in by and o['ref'] not in refs)
  l=label(o['label']);need(l.casefold() not in names);names.add(l.casefold());refs.add(o['ref']);t=types[o['ref']]
  need(o['export'] in ({'none','csv'} if t=='table' else {'none','txt'}));visit(o['ref'])
 need(reached==set(by))
 return types
def description(g):
 types=compile_goal(g);by={n['id']:n for n in g['nodes']};labels={}
 lines=[g['title'],'Tylko wybrane w systemie lokalne pliki; bez internetu. Eksport to osobny zapis nowego pustego pliku w Pamięci wewnętrznej; wejścia muszą być niepuste i z tej samej pamięci.']
 for n in g['nodes']:
  op=n['op'];i=n['id']
  if op=='file':v='Otwórz '+n['label']+' ('+n['format']+(f", separator {n['separator']}" if n['format']=='csv' else '')+')'
  else:
   v=labels[n['input']]
   if op=='lines':v='Wiersze tekstu z '+v
   if op in ('filter_lines','where'):v='Filtr '+v+(f" kolumna {n['column']}" if op=='where' else '')+f", {n['match']}: „{n['literal']}”"+(' (wielkość liter)' if n['case_sensitive'] else ' (bez rozróżnienia wielkości liter)')
   if op=='columns':v='Kolumny '+', '.join(n['columns'])+' z '+v
   if op=='take':v=f"Pierwsze {n['limit']} z "+v
   if op=='count':v='Policz pozycje z '+v
   if op=='join':v='Połącz tekst z '+v+' ('+n['separator']+')'
  labels[i]=v
 for o in g['outputs']:lines.append(o['label']+': '+labels[o['ref']]+ ('; osobny zapis '+o['export'].upper() if o['export']!='none' else ''))
 return '\n'.join(lines)
# Exact template bytes are pinned after source review. No caller path or code.
PINNED={'CsvCheck053.java': '724b153715cca177edea7ad5d54eb588393659845af856403b8ae572285b6405', 'DocumentFlow.java': '6eadb0921f482880756c1cec2e24f399a4278e91c16cf5547bd95e6d188da357', 'DocumentFlowActivity.java': '61b19b5518ae5de19d44112da283753742508d41a0ffa95c0aaee444f2c02f9c', 'DocxReader.java': 'c7dff454498f03fb26b5ef552f07e8c3e3a85d4ae4af298cb272296b67d87669'}
def template():
 data={}
 for n,expected in PINNED.items():
  b=(HERE/n).read_bytes();need(sha(b)==expected);data[n]=b
 need(set(data)=={'DocxReader.java','CsvCheck053.java','DocumentFlow.java','DocumentFlowActivity.java'})
 return data
def members(g):
 compile_goal(g);t=template();pkg='pl.bob.document.f'+sha(canonical(g))[:12]
 manifest=f'<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="{pkg}" android:versionCode="1" android:versionName="1.0"><uses-sdk android:minSdkVersion="28" android:targetSdkVersion="35"/><application android:label="Bob Dokumenty" android:theme="@android:style/Theme.Material.Light.NoActionBar" android:allowBackup="false" android:usesCleartextTraffic="false"><activity android:name="pl.localagent.ai.DocumentFlowActivity" android:exported="true"><intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity></application></manifest>\n'
 return {'AndroidManifest.xml':manifest.encode(),'assets/goal.json':canonical(g),'README.txt':(description(g)+'\nŹródła, nie APK. DOCX tylko treść, bez obrazów/układu. Odczyt lokalnych Pobranych możliwy, eksport tylko z wejść w Pamięci wewnętrznej i do nowego pustego pliku. CSV: jednoznaczne nagłówki, jawny separator, formuły nie są wykonywane; eksport komórek formuł zabezpiecza je apostrofem.\n').encode(),'src/pl/bob/docxviewer/DocxReader.java':t['DocxReader.java'],**{'src/pl/localagent/ai/'+n:t[n] for n in ('CsvCheck053.java','DocumentFlow.java','DocumentFlowActivity.java')}}
def source_archive(g):
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
  for n,b in sorted(members(g).items()):
   i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b)
 raw=out.getvalue();need(source_goal(raw)==g);return raw
def source_goal(raw):
 try:
  need(type(raw)is bytes and 22<=len(raw)<=65536 and raw[-22:-18]==b'PK\x05\x06' and raw[-2:]==b'\0\0')
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   need(len(z.namelist())==7 and len(set(z.namelist()))==7 and all(not i.is_dir() and not stat.S_ISLNK(i.external_attr>>16) and i.file_size<=30000 for i in z.infolist()))
   g=json.loads(z.read('assets/goal.json'));expected=members(g);need(set(z.namelist())==set(expected) and all(z.read(n)==b for n,b in expected.items()));return g
 except (ValueError,TypeError,KeyError,OSError,zipfile.BadZipFile,UnicodeError,RecursionError):return None
