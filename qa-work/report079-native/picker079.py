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
def inspect(xml,owner,marker=None,typing=False,device=None):
 # Pure metadata observation; no device operations. A caller must separately
 # verify actual owned canonical directory and marker bytes before any effect.
 if owner not in PKGS:return None
 try:r=ET.fromstring(xml)
 except (ET.ParseError,TypeError):return None
 nodes=[n for n in r.iter('node') if n.get('package')==owner and box(n)]
 def by(rid,cls):
  return [n for n in nodes if n.get('resource-id')==rid and n.get('class')==cls]
 header=only(by(owner+':id/header_title','android.widget.TextView'))
 crumbs=[n.get('text') for n in by(owner+':id/breadcrumb_text','android.widget.TextView')]
 edit=only(by('android:id/title','android.widget.EditText'))
 save=only(by('android:id/button1','android.widget.Button'))
 if any(n is None for n in (header,edit,save)):return None
 if len(crumbs)==1 and crumbs[0] in ROOTS:
  root=crumbs[0];public_dir=ROOTS[root];expected_marker=marker
 elif type(device)is str and re.fullmatch(r'[A-Za-z0-9._ -]{1,80}',device) and crumbs==[device,'Documents','BobQA']:
  # Only this exact synthetic project root, no generic nested-path inference.
  root='BobQA';public_dir='Documents/BobQA';expected_marker=marker
 else:return None
 if header.get('text')!='Files in '+root:return None
 if edit.get('enabled')!='true' or save.get('text') not in ('SAVE','ZAPISZ'):return None
 if typing:
  if edit.get('focused')!='true' or save.get('enabled') not in ('true','false'):return None
 elif save.get('enabled')!='true':return None
 filename=edit.get('text')
 if filename is None or len(filename)>255 or any(c in filename for c in ('/','\\','\n','\r','\x00')):return None
 if not typing and (not filename or not filename.lower().endswith('.pdf')):return None
 if marker is not None and not re.fullmatch(r'BobReport079Marker_[A-Za-z0-9]{16}\.pdf',marker):return None
 markers=[n for n in nodes if expected_marker and n.get('class')=='android.widget.TextView' and n.get('text')==expected_marker and n.get('resource-id') not in (owner+':id/header_title',owner+':id/breadcrumb_text')]
 exact_marker=len(markers)==1
 # Name and path authorization are never conferred by this pure observation.
 return Scope(owner,root,public_dir,filename,box(edit),box(save),exact_marker,False)
