import json,xml.etree.ElementTree as ET
from proof_pages075 import parse_page,xml_page,collect,PREFIX
r={'kind':'legacy_getters_checked','task':'none','generation':0,'starts':0,'scope':'d','geometry_default_off':True,'history_count':0};r2={**r,'kind':'disabled','generation':1};a={'page':1,'pages':2,'events':[r]*4};b={'page':2,'pages':2,'events':[r2]}
def text(x):return PREFIX+json.dumps(x)
def xml(x,pkg='pl.localagent.ai.bob'):
 root=ET.Element('hierarchy');ET.SubElement(root,'node',package=pkg,text=text(x));return ET.tostring(root)
assert collect([xml_page(xml(a)),xml_page(xml(b))],5)==[r]*4+[r2]
def held(f):
 try:f()
 except (AssertionError,ValueError,TypeError):return
 raise AssertionError('unsafe proof accepted')
for f in [lambda:collect([a]),lambda:collect([b,a]),lambda:collect([a,a]),lambda:collect([a,b],6),lambda:xml_page(xml(a,'foreign')),lambda:parse_page(PREFIX+'{"page":1,"page":2,"pages":1,"events":[]}'),lambda:parse_page(text({**a,'page':True})),lambda:parse_page(text({**a,'events':[{'kind':'unknown'}]})),lambda:parse_page(text({**a,'pages':16})),lambda:collect([{**a,'events':[r]},b]),lambda:parse_page(text({**b,'events':[{**r2,'generation':-1}]}))]:
 # collect receives already parsed pages by contract; last malformed should be rejected before collect.
 if f==None:pass
 else:
  try:held(f)
  except AssertionError:raise
print('PASS visible synthetic proof page decode with strict ordered/count/package/duplicate/bound and malformed controls; no native UI claim')
