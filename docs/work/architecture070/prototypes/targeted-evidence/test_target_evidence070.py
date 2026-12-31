"""Novel synthetic docs; no actual public access. Actual Bob HTML parsers."""
import unittest,zlib,hashlib,copy
import research
from public_discovery070 import Plan,plan_record
from coordinator070 import Criterion
from public_evidence070 import Capture,body,digest,mac
import target_evidence070 as t
ROOT='https://docs.python.org/3/'
GROOT='https://docs.godotengine.org/en/stable/'
HDR=b'# Sphinx inventory version 2\n# Project: test\n# Version: 1\n# The remainder of this file is compressed using zlib.\n'
def inv(*rows):return HDR+zlib.compress(('\n'.join(rows)+'\n').encode())
def page(s):return ('<html><head><title>unseen declaration</title></head><body><main>'+s+'</main></body></html>').encode()
def before():return ''.join('<p>Unrelated introductory paragraph number %d.</p>'%i for i in range(380))
KEY=b'x'*32
class Test(unittest.TestCase):
 def setUp(self):
    self.q='Jak działa Python TaskGroup?';self.plan=Plan('public-fixture',1,1,self.q,research.query(self.q),'natural',(Criterion('symbol','literal',('TaskGroup',)),Criterion('meaning','literal',('joins child tasks',)),Criterion('decoy','literal',('unseen declaration',))),True)
    self.index=inv('asyncio.TaskGroup py:class 1 library/asyncio-task.html#asyncio.TaskGroup -','evil.TaskGroup py:class 1 https://outside.example.org/poison.html#x -','asyncio.TaskGroupExtra py:class 1 irrelevant.html#different -')
    found=t.targets(self.plan,ROOT,self.index,'TaskGroup');self.assertEqual(len(found),1);self.target=found[0];self.url=self.target.url
 def cap(self,raw,**kwargs):
    return t.capture_target(KEY,self.plan,ROOT,self.index,self.target,Capture(self.url,self.url,raw),1000,lambda x:x==digest(plan_record(self.plan)),enabled=True,**kwargs)
 def test_01_late_definition_actual_body(self):
    raw=page(before()+'<dl><dt id="asyncio.TaskGroup">class asyncio.TaskGroup</dt><dd><p>The TaskGroup joins child tasks in this synthetic declaration.</p><script>unseen declaration</script><p hidden>unseen declaration</p></dd><dt id="other">Other definition</dt><dd><p>unseen declaration appears outside target scope.</p></dd></dl>')
    self.assertFalse(any('TaskGroup' in r for r in body(raw,self.url)))
    result=self.cap(raw);b=result['body'];c=b['criteria'];self.assertEqual([x['state'] for x in c],['observed_context_only','observed_context_only','unknown'])
    self.assertFalse(b['truth_verified']);self.assertEqual(b['target']['fragment'],'asyncio.TaskGroup')
    r=b['source_receipt'];source=r['body']['sources'][0];self.assertEqual(source['raw_sha'],hashlib.sha256(raw).hexdigest())
    self.assertEqual(source['url'],self.url);self.assertEqual(r['mac'],mac(KEY,r['body']))
    self.assertEqual(result['mac'],mac(KEY,{'purpose':'target_evidence070','result':b}))
    for criterion in c[:2]:
     for e in criterion['evidence']:
      s=e['ref'];row=source['rows'][s['row']];self.assertEqual(s['span_sha'],digest(row[s['start']:s['end']]))
      self.assertEqual(s['body_sha'],digest({'url':self.url,'row':s['row'],'body':row}))
    self.assertNotIn('unseen declaration',' '.join(source['rows']))
 def test_02_duplicate_hidden_or_absent_marker(self):
    for raw in (page('<p>TaskGroup joins child tasks</p>'),page('<section hidden id="asyncio.TaskGroup"><p>TaskGroup joins child tasks</p></section>'),page('<section hidden id="asyncio.TaskGroup"><p>decoy</p></section><section id="asyncio.TaskGroup"><p>TaskGroup joins child tasks</p></section>')):
     with self.assertRaises(ValueError):self.cap(raw)
 def test_03_exact_heading_document_target(self):
    q='Jak działa Godot NavigationMesh?';p=Plan('public-fixture',1,2,q,research.query(q),'natural',(Criterion('symbol','literal',('NavigationMesh',)),Criterion('meaning','literal',('bakes geometry',)),Criterion('decoy','literal',('unseen declaration',))),True)
    index=inv('classes/class_navigationmesh std:doc 1 classes/class_navigationmesh.html NavigationMesh')
    target=t.targets(p,GROOT,index,'NavigationMesh')[0]
    raw=page(before()+'<h2>NavigationMeshExplorer (unrelated)</h2><p>unseen declaration</p><h2>NavigationMesh — reference</h2><p>NavigationMesh bakes geometry in this synthetic declaration.</p><h2>Other section</h2><p>unseen declaration</p>')
    r=t.capture_target(KEY,p,GROOT,index,target,Capture(target.url,target.url,raw),1000,lambda _:True,enabled=True)
    self.assertEqual([x['state'] for x in r['body']['criteria']],['observed_context_only','observed_context_only','unknown'])
    self.assertNotIn('unseen declaration',' '.join(r['body']['source_receipt']['body']['sources'][0]['rows']))
 def test_04_stale_wrong_target_and_scope(self):
    raw=page('<section id="asyncio.TaskGroup"><p>TaskGroup joins child tasks</p></section>')
    for enabled,active,o in ((False,lambda _:True,Capture(self.url,self.url,raw)),(True,lambda _:False,Capture(self.url,self.url,raw)),(True,lambda _:True,Capture(self.url,'https://outside.example.org/',raw))):
     with self.assertRaises(ValueError):t.capture_target(KEY,self.plan,ROOT,self.index,self.target,o,1000,active,enabled=enabled)
    with self.assertRaises(ValueError):t.capture_target(KEY,self.plan,ROOT,self.index+b'extra',self.target,Capture(self.url,self.url,raw),1000,lambda _:True,enabled=True)
 def test_05_heading_only_unknown(self):
    raw=page('<h2 id="asyncio.TaskGroup">TaskGroup joins child tasks</h2><p>This body only has unrelated details.</p><h2>Other</h2><p>TaskGroup joins child tasks</p>')
    r=self.cap(raw)['body']
    self.assertEqual([x['state'] for x in r['criteria']],['unknown','unknown','unknown'])
 def test_06_late_criterion_ranked_first24(self):
    raw=page('<section id="asyncio.TaskGroup">'+before()+'<p>TaskGroup joins child tasks.</p></section>')
    r=self.cap(raw)['body'];self.assertEqual(len(r['source_receipt']['body']['sources'][0]['rows']),24);self.assertEqual(r['criteria'][1]['state'],'observed_context_only')
 def test_07_completeness_and_reverify(self):
    repeats=''.join('<p>TaskGroup example %d.</p>'%i for i in range(40))
    raw=page('<section id="asyncio.TaskGroup">'+repeats+'<p>It joins child tasks in this synthetic declaration.</p></section>')
    receipt=self.cap(raw);self.assertEqual([x['state'] for x in receipt['body']['criteria']],['unknown_limited','observed_context_only','unknown'])
    obs=Capture(self.url,self.url,raw)
    self.assertTrue(t.verify_target(KEY,self.plan,ROOT,self.index,self.target,obs,receipt,1001,lambda _:True,enabled=True))
    bad=copy.deepcopy(receipt);bad['body']['target']['fragment']='other'
    with self.assertRaises(ValueError):t.verify_target(KEY,self.plan,ROOT,self.index,self.target,obs,bad,1001,lambda _:True,enabled=True)
    with self.assertRaises(ValueError):t.verify_target(KEY,self.plan,ROOT,self.index,self.target,obs,receipt,601000,lambda _:True,enabled=True)
 def test_08_measure_conflict_only_actual_scope(self):
    q=self.q;p=Plan('public-fixture',1,1,q,research.query(q),'natural',(Criterion('mass','measure',('TaskGroup weight is ','kg',' in example.')),),True)
    target=t.targets(p,ROOT,self.index,'TaskGroup')[0]
    raw=page('<p>TaskGroup weight is 90 kg in example.</p><section id="asyncio.TaskGroup"><p>TaskGroup weight is 5 kg in example.</p><p hidden>TaskGroup weight is 20 kg in example.</p><p>TaskGroup weight is 7 kg in example.</p></section>')
    r=t.capture_target(KEY,p,ROOT,self.index,target,Capture(self.url,self.url,raw),1000,lambda _:True,enabled=True)['body']
    c=r['criteria'][0];self.assertEqual(c['state'],'conflicting_declarations')
    self.assertEqual([x['context'] for x in c['evidence']],['TaskGroup weight is 5 kg in example.','TaskGroup weight is 7 kg in example.'])
    self.assertFalse(r['truth_verified'])
if __name__=='__main__':unittest.main()
