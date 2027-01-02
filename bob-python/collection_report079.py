"""Versioned source-only reviewed collection report provider; no install/build/remote action."""
from pathlib import Path
import hashlib,io,json,re,stat,zipfile,zlib
import collection_graph071 as legacy
from personal_memory import sensitive
from project_read import scrub
from template_pins079 import PINNED
ROOT=Path(__file__).parent
KIND='collection_report079';STEM='Bob-Collection-Report'
NAMES=set(PINNED)|{'AndroidManifest.xml','assets/goal.json','assets/report.json','README.txt'}
def need(v):
 if not v:raise ValueError('Niepotwierdzony plan raportu PDF.')
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def keys(o,*k):return type(o)is dict and set(o)==set(k)
def title(s):
 need(type(s)is str and 1<=len(s)<=64 and s.strip()==s and not sensitive(s) and scrub(s)==s and all(32<=ord(c)<=126 or c in 'ĄĆĘŁŃÓŚŹŻąćęłńóśźż' for c in s));return s
def compile_goal(g):
 need(keys(g,'platform','collection','report') and g['platform']=='android_records_report' and len(canonical(g))<=16384)
 c=g['collection'];r=g['report'];schemas=legacy.compile_goal(c)
 need(keys(r,'version','title','table_ref','summary_refs') and type(r['version'])is int and r['version']==1);title(r['title'])
 outputs={o['ref']:o for o in c['outputs']};ref=r['table_ref'];summ=r['summary_refs']
 need(type(ref)is str and ref in outputs and schemas[ref] is not None and type(summ)is list and len(summ)<=4 and all(type(k)is str and k in outputs and schemas[k] is None for k in summ) and len(set(summ))==len(summ))
 return {'title':r['title'],'table':ref,'summary_refs':list(summ)}
def preview(g):
 spec=compile_goal(g);by={o['ref']:o['label'] for o in g['collection']['outputs']}
 return legacy.preview(g['collection'])+'\nRaport PDF: '+spec['title']+'; widok: '+by[spec['table']]+'; podsumowania: '+(', '.join(by[x] for x in spec['summary_refs']) or 'bez podsumowań')+'. Wszystkie wybrane zapisane rekordy, maksymalnie 200 pozycji / 40 stron A4, tylko znaki ASCII i polskie litery, nie obcina tekstu. Osobne przygotowanie i osobny zapis nowego lokalnego pliku; bez drukowania i internetu. To źródła, nie APK.'
def members(g):
 compile_goal(g);pkg='pl.bob.report.f'+sha(canonical(g))[:12]
 data={}
 for n,h in PINNED.items():
  b=(ROOT/'template'/n.removeprefix('src/')).read_bytes();need(sha(b)==h);data[n]=b
 data['AndroidManifest.xml']=(f'<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="{pkg}" android:versionCode="1" android:versionName="1.0"><uses-sdk android:minSdkVersion="28" android:targetSdkVersion="35"/><application android:label="Bob Rejestr PDF" android:theme="@android:style/Theme.Material.Light.NoActionBar" android:allowBackup="false" android:usesCleartextTraffic="false"><activity android:name="pl.bob.collection.CollectionReportActivity079" android:exported="true"><intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity></application></manifest>\n').encode()
 data['assets/goal.json']=canonical(g['collection']);data['assets/report.json']=canonical(g['report']);data['README.txt']=(preview(g)+'\n').encode();return data
def packed(g,*,creator=3,compression=zipfile.ZIP_STORED):
 # Fixed metadata and no zlib dependency for newly generated archives.
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w',compression=compression,allowZip64=False) as z:
  for n,b in sorted(members(g).items()):
   i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.create_system=creator;i.compress_type=compression;i._compresslevel=9;z.writestr(i,b)
 return out.getvalue()
def source_archive(g):
 b=packed(g);need(source_goal(b)==g);return b
def source_goal(raw):
 try:
  need(type(raw)is bytes and 22<=len(raw)<=65536 and raw[-22:-18]==b'PK\x05\x06' and raw[-2:]==b'\0\0')
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   names=z.namelist();need(names==sorted(NAMES) and len(names)==len(NAMES) and all(not i.is_dir() and not stat.S_ISLNK(i.external_attr>>16) and i.flag_bits==0 and i.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED) and i.file_size<=30000 and not i.extra and not i.comment for i in z.infolist()))
   g={'platform':'android_records_report','collection':json.loads(z.read('assets/goal.json')),'report':json.loads(z.read('assets/report.json'))}
   expected=members(g);need(all(z.read(n)==b for n,b in expected.items()) and z.testzip() is None)
  # Exact canonical Python ZIP, including central+local names, metadata and byte order.
  # Permit only exact full regenerated layouts. Older synthetic report receipts remain tied
  # to their original raw bytes. Old deflate output may be unverified on a differing zlib;
  # never silently rewrite an old saved receipt or weaken the member/container guard.
  need(packed(g)==raw or any(packed(g,creator=system,compression=zipfile.ZIP_DEFLATED)==raw for system in (0,3)));return g
 except (ValueError,TypeError,KeyError,OSError,zipfile.BadZipFile,zlib.error,UnicodeError,RecursionError):return None
def anchor(raw,state='source_ready',source=None):
 need(state=='source_ready' and (source is None or raw==source) and source_goal(raw) is not None)
 return {'kind':KIND,'source_sha':sha(raw),'archive_sha':sha(raw),'build_state':'source_ready'}
def valid_archive(raw,a):
 try:return a==anchor(raw)
 except (ValueError,TypeError,KeyError):return False
def toolchain_status():return False
def build_archive(raw):raise ValueError('Źródła PDF są gotowe do osobnej weryfikacji. Nie potwierdzono kompilacji APK.')
def message(g):return 'Zachowałem zweryfikowane źródła programu Android (ZIP). '+compile_goal(g)['title']+'. PDF wymaga osobnego przygotowania i zapisu nowego lokalnego pliku. To źródła, nie APK; działanie PDF na Androidzie nie zostało jeszcze sprawdzone.'
