"""Locked synthetic novel app goals, exact generated ZIP + actual isolated Java execution."""
import base64,copy,hashlib,io,json,sys,tempfile,zipfile,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import document_graph070 as p
from xml.sax.saxutils import escape
CP=str(ROOT/'classes')+':'+str(ROOT.parent/'shared-sdk35/json-20240303.jar')
def graph(title,nodes,outputs):return {'platform':'android','network':'none','title':title,'nodes':nodes,'outputs':outputs}
def f(i,fmt,label,sep=None):
 x={'id':i,'op':'file','format':fmt,'label':label}
 if sep:x['separator']=sep
 return x
def n(i,op,source,**extra):return dict(id=i,op=op,input=source,**extra)
def out(ref,label,export='none'):return dict(ref=ref,label=label,export=export)
G1=graph('Lista pilnych zadań',[f('notes','text','Notatka'),n('rows','lines','notes'),n('urgent','filter_lines','rows',literal='pilne',match='contains',case_sensitive=False),n('count','count','urgent')],[out('urgent','Pilne zadania','txt'),out('count','Liczba')])
G2=graph('Lista zwrotów sprzętu',[f('data','csv','Inwentarz','semicolon'),n('open','where','data',column='Stan',literal='Zwrot',match='equals',case_sensitive=True),n('cols','columns','open',columns=['Nazwa','Cena']),n('count','count','open')],[out('cols','Zwroty','csv'),out('count','Ile zwrotów')])
G3=graph('Protokół usterek',[f('report','docx','Protokół'),n('rows','lines','report'),n('issues','filter_lines','rows',literal='usterka',match='contains',case_sensitive=False),n('first','take','issues',limit=2),n('body','join','first',separator='space'),n('total','count','issues')],[out('body','Pierwsze dwie','txt'),out('total','Wszystkie usterki')])
G4=graph('Odbiór magazynu',[f('report','docx','Protokół'),n('lines','lines','report'),n('issues','filter_lines','lines',literal='USTERKA',match='contains',case_sensitive=True),n('ic','count','issues'),f('data','csv','Stany','semicolon'),n('back','where','data',column='Stan',literal='Zwrot',match='equals',case_sensitive=True),n('bc','count','back')],[out('ic','Usterki'),out('bc','Zwroty')])
CT=b'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'
REL=b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'
def docx(rows,evil=None):
 xml=('<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'+''.join('<w:p><w:r><w:t>'+escape(x)+'</w:t></w:r></w:p>' for x in rows)+'</w:body></w:document>').encode()
 b=io.BytesIO()
 with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml',CT);z.writestr('_rels/.rels',REL if evil!='external' else REL.replace(b'Target="word/document.xml"',b'Target="https://invalid.example/doc" TargetMode="External"'))
  z.writestr('word/document.xml',xml if evil!='dtd' else b'<!DOCTYPE w:document [<!ENTITY mine SYSTEM "file:///never-read">]>'+xml.replace(b'usterka',b'&mine;'))
  if evil=='escape':z.writestr('../outside','bad')
 return b.getvalue()
TEXT='zwykłe\nPILNE: filtr\nPilne: wąż\nkoniec\n'.encode()
CSV='Nazwa;Stan;Cena\nŻyrafa;Zwrot;50\nWiertarka;Wydany;80\n"=2+2";Zwrot;"+10"\n'.encode()
DOC=docx(['Protokół odbioru','USTERKA: kabel','usterka: obudowa','Sprawne','USTERKA: klamra'])
def file_map(t,values):
 by={}
 for k,b in values.items():
  q=t/(k+'.bin');q.write_bytes(b);by[k]=q
 return by
def execute(t,g,values,hold=False,source=True):
 if source:
  z=p.source_archive(g);assert p.source_goal(z)==g
  # The actual tested runtime classes were compiled from exact template bytes
  # included in each source ZIP. No arbitrary inputs become code.
  with zipfile.ZipFile(io.BytesIO(z)) as archive:
   for name in p.template():
    n=next(n for n in archive.namelist() if n.endswith('/'+name));assert archive.read(n)==p.template()[name]
   assert b'uses-permission' not in archive.read('AndroidManifest.xml')
  q=t/'goal.json';q.write_bytes(p.canonical(g))
 else:q=t/'goal.json';q.write_bytes(p.canonical(g))
 paths=file_map(t,values);args=[]
 for k,v in paths.items():args.extend([k,str(v)])
 before={k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in paths.items()}
 proc=subprocess.run(['java','-cp',CP,'pl.localagent.ai.DocumentFlowProbe',str(q),*args],capture_output=True,timeout=10)
 assert before=={k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in paths.items()}
 if hold:assert proc.returncode==2 and proc.stdout.strip()==b'HOLD',(proc.returncode,proc.stdout,proc.stderr);return None
 assert proc.returncode==0,(proc.stdout,proc.stderr)
 return json.loads(proc.stdout)
def exported(r):return base64.b64decode(r['export']) if r['export'] else None
def main():
 with tempfile.TemporaryDirectory() as td:
  t=Path(td)
  r=execute(t,G1,{'notes':TEXT});assert r[0]['preview']=='PILNE: filtr\nPilne: wąż' and r[1]['preview']=='2' and exported(r[0])=='PILNE: filtr\nPilne: wąż'.encode()
  print('PASS unseen plaintext task filter/count/local TXT export, exact source and original bytes')
  r=execute(t,G2,{'data':CSV});assert r[0]['preview']=='Nazwa | Cena\nŻyrafa | 50\n=2+2 | +10\n' and r[1]['preview']=='2'
  assert exported(r[0])=='"Nazwa","Cena"\r\n"Żyrafa","50"\r\n"\'=2+2","\'+10"\r\n'.encode()
  print('PASS unseen CSV filter/projection/count, exact preview and formula-neutralized CSV export')
  r=execute(t,G3,{'report':DOC});assert r[0]['preview']=='USTERKA: kabel usterka: obudowa' and r[1]['preview']=='3'
  assert exported(r[0])=='USTERKA: kabel usterka: obudowa'.encode()
  print('PASS actual audited DOCX OPC parse, filter/take/join/count and exact TXT output')
  r=execute(t,G4,{'report':DOC,'data':CSV});assert [x['preview'] for x in r]==['2','2']
  print('PASS multi-input mixed DOCX/CSV composition, independent verified results')
  negative=[(G1,{'notes':b'\xff\xfe'}),(G1,{'notes':b'a\n'*5001}),(G2,{'data':b'Nazwa;Stan;Stan\na;Zwrot;1\n'}),(G2,{'data':b'Nazwa;Stan\na;Zwrot;extra\n'}),(G2,{'data':b'Nazwa;Inny\na;Zwrot\n'})]
  negative.extend((G3,{'report':docx(['usterka'],evil)}) for evil in ('dtd','external','escape'))
  negative.append((G3,{'report':b'PK\x03\x04broken'}))
  oversized=docx(['x'*(4*1024*1024+1)]);assert len(oversized)<16000;negative.append((G3,{'report':oversized}))
  for g,files in negative:execute(t,g,files,hold=True)
  print('PASS 10 actual malformed/adversarial data holds (including compressed XML beyond bound), originals unchanged')
  bad=[]
  for fn in (lambda x:x.update(network='internet'),lambda x:x['nodes'][1].update(op='exec'),lambda x:x['nodes'][1].update(input='count'),lambda x:x['nodes'].append(f('unused','text','Inny')),lambda x:x['outputs'][0].update(export='csv'),lambda x:x['nodes'][0].update(label='foo\u202ebar')):
   x=copy.deepcopy(G1);fn(x);bad.append(x)
  for g in bad:
   try:p.compile_goal(g)
   except (ValueError,TypeError):pass
   else:raise AssertionError('Python allowed invalid graph')
   execute(t,g,{'notes':TEXT},hold=True,source=False)
  print('PASS 6 exact invalid graph holds in Python compiler + Java runtime')
  raw=p.source_archive(G1)
  for corrupt in ('code','extra'):
   target=io.BytesIO()
   with zipfile.ZipFile(io.BytesIO(raw)) as z,zipfile.ZipFile(target,'w') as new:
    for name in z.namelist():
     b=z.read(name)
     if corrupt=='code' and name.endswith('DocumentFlow.java'):b+=b' '
     new.writestr(name,b)
    if corrupt=='extra':new.writestr('extra','bad')
   assert p.source_goal(target.getvalue()) is None
  print('PASS source Java-byte tamper/extra archive member holds')
  # Frozen sample generated source artifacts contain no actual input data.
  for i,g in enumerate((G1,G2,G3,G4),1):
   (ROOT/'artifacts'/f'app{i}-source.zip').write_bytes(p.source_archive(g))
   (ROOT/'artifacts'/f'app{i}-goal.json').write_bytes(p.canonical(g))
   print('Source',i,p.sha(p.source_archive(g)))
if __name__=='__main__':main()
