from dataclasses import dataclass
import re,xml.etree.ElementTree as ET
PKGS=('com.google.android.documentsui','com.android.documentsui')
ROOTS={'Downloads':'Download','Documents':'Documents'}
@dataclass(frozen=True)
class Scope:
 owner:str
 root:str
 public_dir:str
 filename:str
 edit:tuple
 save:tuple
 marker_verified:bool
 safe_to_enter:bool
def box(n):
 m=re.fullmatch(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]',n.get('bounds',''))
 if not m:return None
 b=tuple(map(int,m.groups()))
 return b if b[2]>b[0] and b[3]>b[1] else None
def only(items):
 return items[0] if len(items)==1 else None
def inspect(xml,owner,marker=None,typing=False):
 # Pure metadata observation; no device operations. A caller must separately
 # verify actual owned canonical directory and marker bytes before any effect.
 if owner not in PKGS:return None
 try:r=ET.fromstring(xml)
 except (ET.ParseError,TypeError):return None
 nodes=[n for n in r.iter('node') if n.get('package')==owner and box(n)]
 def by(rid,cls):
  return [n for n in nodes if n.get('resource-id')==rid and n.get('class')==cls]
 header=only(by(owner+':id/header_title','android.widget.TextView'))
 crumb=only(by(owner+':id/breadcrumb_text','android.widget.TextView'))
 edit=only(by('android:id/title','android.widget.EditText'))
 save=only(by('android:id/button1','android.widget.Button'))
 if any(n is None for n in (header,crumb,edit,save)):return None
 root=crumb.get('text')
 if root not in ROOTS or header.get('text')!='Files in '+root:return None
 if edit.get('enabled')!='true' or save.get('text') not in ('SAVE','ZAPISZ'):return None
 if typing:
  if edit.get('focused')!='true' or save.get('enabled') not in ('true','false'):return None
 elif save.get('enabled')!='true':return None
 filename=edit.get('text')
 if filename is None or len(filename)>255 or any(c in filename for c in ('/','\\','\n','\r','\x00')):return None
 if not typing and (not filename or not filename.lower().endswith('.zip')):return None
 if marker is not None and not re.fullmatch(r'BobWizardGate_[A-Za-z0-9]{16}\.zip',marker):return None
 markers=[n for n in nodes if marker and n.get('class')=='android.widget.TextView' and n.get('text')==marker and n.get('resource-id') not in (owner+':id/header_title',owner+':id/breadcrumb_text')]
 exact_marker=len(markers)==1
 # Name and path authorization are never conferred by this pure observation.
 return Scope(owner,root,ROOTS[root],filename,box(edit),box(save),exact_marker,False)
if __name__=='__main__':
 def fixture(root='Downloads',owner=PKGS[0],marker='BobWizardGate_0123456789abcdef.zip',dup=False,alien=False,nested=False,disabled=False):
  r=ET.Element('hierarchy')
  def n(rid,cls,text,enabled='true',package=owner):
   ET.SubElement(r,'node',{'package':package,'resource-id':rid,'class':cls,'text':text,'enabled':enabled,'bounds':'[20,30][500,100]'})
  n(owner+':id/header_title','android.widget.TextView','Files in '+root)
  n(owner+':id/breadcrumb_text','android.widget.TextView',root)
  if nested:n(owner+':id/breadcrumb_text','android.widget.TextView','Another')
  n('android:id/title','android.widget.EditText','Bob-Rejestr-source.zip')
  n('android:id/button1','android.widget.Button','SAVE','false' if disabled else 'true')
  if dup:n('android:id/button1','android.widget.Button','SAVE')
  if marker:n(owner+':id/title','android.widget.TextView',marker,package=PKGS[1] if alien else owner)
  return ET.tostring(r)
 m='BobWizardGate_0123456789abcdef.zip'
 for root in ROOTS:
  q=inspect(fixture(root=root),PKGS[0],m);assert q and q.root==root and q.marker_verified and not q.safe_to_enter
 assert inspect(fixture(marker=None),PKGS[0],m).marker_verified is False
 assert inspect(fixture(alien=True),PKGS[0],m).marker_verified is False
 for x in [fixture(root='Other'),fixture(nested=True),fixture(dup=True),fixture(disabled=True),fixture(owner='alien')]:assert inspect(x,PKGS[0],m) is None
 assert inspect(fixture(),'alien',m) is None
 assert inspect(fixture(),PKGS[0],'../x.zip') is None
 rr=ET.fromstring(fixture(disabled=True));e=next(n for n in rr.iter('node') if n.get('class')=='android.widget.EditText');e.set('focused','true');e.set('text','')
 assert inspect(ET.tostring(rr),PKGS[0],m) is None
 typed=inspect(ET.tostring(rr),PKGS[0],m,typing=True);assert typed is not None and typed.filename=='' and not typed.safe_to_enter
 print('PASS 2 root observations, 2 missing/foreign marker observations no authority, 7 ambiguous/foreign/malformed negative holds; no actual device action')
