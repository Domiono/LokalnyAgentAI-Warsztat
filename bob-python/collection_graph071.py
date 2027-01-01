"""Bounded local collection dataflow. No model dispatch, dynamic code, or file imports."""
from pathlib import Path
import hashlib,io,json,re,stat,zipfile,zlib
from personal_memory import sensitive
from project_read import scrub
from native_form069 import checked as form_checked,static as form_template
ROOT=Path(__file__).parent
TYPES=('tekst','liczba','data')
ID=re.compile('[a-z][a-z0-9_]{0,20}')
def need(v):
    if not v:raise ValueError('Niepotwierdzony plan zbioru danych.')
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(v):return hashlib.sha256(v).hexdigest()
def keys(o,*ks):return type(o)is dict and set(o)==set(ks)
def ident(v):return type(v)is str and ID.fullmatch(v) and v!='records'
def label(v):
    need(type(v)is str and 1<=len(v)<=36 and form_checked([{'label':v,'type':'tekst'}])==[{'label':v,'type':'tekst'}] and not sensitive(v) and scrub(v)==v)
    return v
def typed(items,limit,allow_empty=False):
    need(type(items)is list and (0 if allow_empty else 1)<=len(items)<=limit)
    by={};labels=set()
    for f in items:
        need(keys(f,'id','label','type') and ident(f['id']) and f['id'] not in by and f['type'] in TYPES)
        l=label(f['label']);need(l.casefold() not in labels);labels.add(l.casefold());by[f['id']]=f
    return by
def compile_goal(g):
    need(keys(g,'platform','network','title','fields','parameters','nodes','outputs') and g['platform']=='android_records' and g['network']=='none' and len(canonical(g))<=8192)
    label(g['title']);fields=typed(g['fields'],8);params=typed(g['parameters'],6,True)
    ns=g['nodes'];outs=g['outputs'];need(type(ns)is list and 1<=len(ns)<=12 and type(outs)is list and 1<=len(outs)<=6)
    schemas={'records':list(fields)};deps={};used_params=set();by={}
    for n in ns:
        need(type(n)is dict and ident(n.get('id')) and n['id'] not in schemas and n.get('input') in schemas and schemas[n['input']] is not None)
        i=n['id'];op=n.get('op');src=schemas[n['input']];deps[i]=n['input'];s=list(src)
        if op=='where':
            need(keys(n,'id','op','input','field','parameter','relation') and n['field'] in src and n['parameter'] in params)
            ft=fields[n['field']]['type'];need(params[n['parameter']]['type']==ft)
            need(n['relation'] in (('eq','contains') if ft=='tekst' else ('eq','gt','gte','lt','lte')))
            used_params.add(n['parameter'])
        elif op=='sort':
            need(keys(n,'id','op','input','field','direction') and n['field'] in src and n['direction'] in ('asc','desc'))
        elif op=='columns':
            cols=n.get('fields');need(keys(n,'id','op','input','fields') and type(cols)is list and 1<=len(cols)<=len(src) and len(set(cols))==len(cols) and all(x in src for x in cols));s=list(cols)
        elif op=='take':
            need(keys(n,'id','op','input','limit') and type(n['limit']) is int and 1<=n['limit']<=1000)
        elif op=='sum':
            need(keys(n,'id','op','input','field') and n['field'] in src and fields[n['field']]['type']=='liczba');s=None
        elif op=='count':
            need(keys(n,'id','op','input'));s=None
        else:raise ValueError('Nieobsługiwana operacja.')
        schemas[i]=s;by[i]=n
    reached=set();seen=set();labels=set()
    for o in outs:
        need(keys(o,'ref','label','export') and o['ref'] in schemas and o['ref'] not in seen and o['export'] in ('none','txt' if schemas[o['ref']] is None else 'csv'))
        l=label(o['label']);need(l.casefold() not in labels);labels.add(l.casefold());k=o['ref'];seen.add(k)
        while k not in reached:
            reached.add(k)
            if k=='records':break
            k=deps[k]
    need(reached==set(schemas) and used_params==set(params))
    return schemas
def preview(g):
    compile_goal(g);fields={f['id']:f['label'] for f in g['fields']};pars={f['id']:f['label'] for f in g['parameters']}
    labels={'records':'zapisane wpisy'};rows=[g['title'],'Nowe wpisy lokalne (maksymalnie 1000). Nie edytuje ani nie usuwa zapisanych wpisów.', 'Pola: '+', '.join(f['label']+' ('+f['type']+')' for f in g['fields']),'Parametry widoków: '+', '.join(p['label']+' ('+p['type']+')' for p in g['parameters'])]
    for n in g['nodes']:
        op=n['op'];s=labels[n['input']]
        if op=='where':desc=f'Filtruj {s}: {fields[n["field"]]} '+{'eq':'równa się','contains':'zawiera (bez rozróżnienia liter)','gte':'≥','lte':'≤','gt':'>','lt':'<'}[n['relation']]+' parametrowi '+pars[n['parameter']]
        elif op=='sort':desc='Sortuj '+s+' według '+fields[n['field']]+(' rosnąco' if n['direction']=='asc' else ' malejąco')
        elif op=='columns':desc='Wybierz kolumny '+', '.join(fields[k] for k in n['fields'])+' z '+s
        elif op=='take':desc='Weź pierwsze '+str(n['limit'])+' z '+s
        elif op=='sum':desc='Zsumuj '+fields[n['field']]+' z '+s
        else:desc='Policz pozycje z '+s
        rows.append(n['id']+': '+desc);labels[n['id']]='kroku '+n['id']
    for o in g['outputs']:rows.append('Wynik '+o['label']+': '+labels[o['ref']]+ ('; osobny zapis '+o['export'].upper() if o['export']!='none' else '; podgląd'))
    return '\n'.join(rows)+'\nBez internetu. Eksport nowego lokalnego pliku; formuły CSV neutralizowane. To źródła, nie APK.'
KIND='collection_flow071';STEM='Bob-Collection'
RULE='src/pl/bob/form/FormRules.java'
NAMES={RULE,'src/pl/bob/collection/CollectionRules.java','src/pl/bob/collection/CollectionActivity.java','AndroidManifest.xml','assets/goal.json','README.txt'}
PINNED={'src/pl/bob/form/FormRules.java': 'f99ccf599f351399caf5528d36f36dd29c95012f6679d337d552135254345ea3', 'src/pl/bob/collection/CollectionRules.java': 'a99c890854119f7e266c76391e72f852dafd01be5f5efc0c846465a15444be89', 'src/pl/bob/collection/CollectionActivity.java': '7df6caf37ba1ab90404f7fb90f5d4dac03eb386827f1f4ea2d63d6ca48d7e573'}
def package_for(g):compile_goal(g);return 'pl.bob.collection.f'+sha(canonical(g))[:12]
def members(g):
    compile_goal(g);r=form_template()[RULE];need(sha(r)==PINNED[RULE]);out={RULE:r}
    for n in ('CollectionRules.java','CollectionActivity.java'):
        path='src/pl/bob/collection/'+n;b=(ROOT/'template'/n).read_bytes();need(sha(b)==PINNED[path]);out[path]=b
    out['AndroidManifest.xml']=('<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="'+package_for(g)+'" android:versionCode="1" android:versionName="1.0"><uses-sdk android:minSdkVersion="28" android:targetSdkVersion="35"/><application android:label="Bob Rejestr" android:theme="@android:style/Theme.Material.Light.NoActionBar" android:allowBackup="false" android:usesCleartextTraffic="false"><activity android:name="pl.bob.collection.CollectionActivity" android:exported="true"><intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity></application></manifest>\n').encode()
    out['assets/goal.json']=canonical(g);out['README.txt']=(preview(g)+'\n').encode();return out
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
            need(set(z.namelist())==NAMES and len(z.namelist())==len(NAMES) and all(not i.is_dir() and not i.flag_bits&1 and i.compress_type==zipfile.ZIP_DEFLATED and not stat.S_ISLNK(i.external_attr>>16) and i.file_size<=30000 for i in z.infolist()))
            g=json.loads(z.read('assets/goal.json'));expected=members(g);need(all(z.read(n)==b for n,b in expected.items()));return g
    except (ValueError,TypeError,KeyError,OSError,zipfile.BadZipFile,zlib.error,RecursionError):return None
