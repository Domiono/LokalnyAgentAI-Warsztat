import xml.etree.ElementTree as ET
from picker079 import inspect,PKGS
owner=PKGS[0];m='BobReport079Marker_Equipment0000001.pdf'
def xml(root='Downloads',crumbs=None,foreign=False,dupe=False,wrongextension=False,marker=True):
 r=ET.Element('hierarchy')
 def n(rid,cls,t,package=owner,enabled='true',focused='false'):
  ET.SubElement(r,'node',{'package':package,'resource-id':rid,'class':cls,'text':t,'enabled':enabled,'focused':focused,'bounds':'[20,30][500,100]'})
 n(owner+':id/header_title','android.widget.TextView','Files in '+root)
 for x in crumbs or [root]:n(owner+':id/breadcrumb_text','android.widget.TextView',x)
 n('android:id/title','android.widget.EditText','Bob-raport.zip' if wrongextension else 'Bob-raport.pdf',focused='true')
 n('android:id/button1','android.widget.Button','SAVE')
 if dupe:n('android:id/button1','android.widget.Button','SAVE')
 if marker:n(owner+':id/title','android.widget.TextView',m,package=PKGS[1] if foreign else owner)
 return ET.tostring(r)
for root in ('Downloads','Documents'):
 s=inspect(xml(root),owner,m);assert s and s.marker_verified and not s.safe_to_enter
 s=inspect(xml(root,marker=False),owner,m);assert s and not s.marker_verified
s=inspect(xml('BobQA',['sdk_gphone64_x86_64','Documents','BobQA']),owner,m,device='sdk_gphone64_x86_64');assert s and s.public_dir=='Documents/BobQA' and s.marker_verified
assert inspect(xml('BobQA',['sdk_gphone64_x86_64','Documents','BobQA']),owner,m,device='alien') is None
for x in (xml('Other'),xml('Documents',['Documents','Another']),xml(dupe=True),xml(wrongextension=True)):assert inspect(x,owner,m) is None
assert not inspect(xml(foreign=True),owner,m).marker_verified
assert inspect(xml(),owner,'../q.pdf') is None and inspect(xml(),'alien',m) is None
print('PASS strict root/filename/marker owner metadata and 8 foreign/ambiguous/invalid holds; no device actions')
