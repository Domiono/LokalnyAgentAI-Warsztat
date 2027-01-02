"""QA-only exact source projection; raw Git materialization; no activation authority."""
import argparse,hashlib,json,os,pathlib,re,subprocess
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=lambda x:(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
def main(a):
 repo=Path(os.environ['GITHUB_WORKSPACE']).resolve(strict=True);runner=Path(os.environ['RUNNER_TEMP']).resolve(strict=True);assert runner!=Path(runner.anchor) and repo not in runner.parents
 assert a.exact.parent.resolve()==runner/"bob-saved-document079-qa" and not a.exact.exists() and not a.exact.is_symlink() and a.proof.resolve().parent==repo
 head=os.environ['GITHUB_SHA'];parent=a.parent;tree=a.tree
 base='7663931c8eeed3d9b7d827c8519c207c8c774098';btree='0f41fbb94baf2702ef8b1aff48815bdb94fc01cc';bmap='18c0718bd9a95e1ffcef477d819b1e83cc34dec28b8ea7dd6d4b87558182f60d'
 def git(*x):return subprocess.check_output(['git','-C',str(repo),*x],timeout=90)
 assert all(re.fullmatch('[a-f0-9]{40}',x) for x in (head,parent,tree))
 e=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text(encoding='utf-8-sig'));assert e['before']==parent and e['after']==head and e['ref']=='refs/heads/'+a.branch and not e['forced'] and not e['created'] and not e['deleted']
 assert git('rev-parse','HEAD').decode().strip()==head and git('rev-list','--parents','-n','1',head).decode().split()==[head,parent] and git('rev-list','--parents','-n','1',parent).decode().split()==[parent,base]
 assert git('rev-parse',parent+'^{tree}').decode().strip()==tree and git('rev-parse',base+'^{tree}').decode().strip()==btree
 def delta(x,y,h):
  b=git('diff','--no-renames','--name-status','-z',x,y);assert sha(b)==h;p=b.split(b'\0');assert p[-1]==b'' and len(p)%2==1
  d={p[i+1].decode('utf-8','strict'):p[i].decode('ascii','strict') for i in range(0,len(p)-1,2)};assert len(d)==(len(p)-1)//2;return d
 ad=delta(parent,head,a.activation_delta);sd=delta(base,parent,a.source_delta)
 assert ad=={a.workflow:'A',a.marker:'A'} and sha(git('cat-file','blob','HEAD:'+a.marker))==a.marker_sha
 assert all(v in ('A','M') and (k.startswith('bob-android/') or k.startswith('qa-work/saved-document079/')) for k,v in sd.items())
 s=git('cat-file','blob','HEAD:qa-work/geometry070/materialize_git_tree070.py');assert sha(s)=='5e2d0303c56c3e80448e76e25361909f332bc3ca4e43e87ca81e62de1e9cf9d4'
 ns={'__name__':'reviewed_materializer'};exec(compile(s,'exact-materializer','exec'),ns);full=ns['materialize'](repo,a.exact,head);assert len(full)==a.count+2
 proj={k:v for k,v in full.items() if k not in ad};assert len(proj)==a.count and sha(raw(proj))==a.source_map
 product={k:v for k,v in proj.items() if not k.startswith('qa-work/saved-document079/')};assert len(product)==a.product_count and sha(raw(product))==a.product_map
 restored={k:v for k,v in proj.items() if k not in sd}
 for k,v in sd.items():
  if v=='M':restored[k]=sha(git('cat-file','blob',base+':'+k))
 assert len(restored)==5440 and sha(raw(restored))==bmap
 a.proof.mkdir(exist_ok=True);(a.proof/'source.txt').write_text(head+'\n');(a.proof/'source-parent.txt').write_text(parent+'\n')
 result={'status':'PASS_EXACT_SOURCE_PROJECTION','head':head,'parent':parent,'tree':tree,'base_map':bmap,'base_count':len(restored),'candidate_map':a.product_map,'candidate_count':a.product_count,'source_map':a.source_map,'source_count':len(proj),'full_map':sha(raw(full)),'full_count':len(full),'source_delta':a.source_delta,'activation_delta':a.activation_delta}
 (a.proof/'source-proof.txt').write_bytes(raw(result));print(json.dumps(result,sort_keys=True))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for name in ('parent','tree','branch','workflow','marker','marker-sha','activation-delta','source-delta','source-map','product-map'):p.add_argument('--'+name,required=True)
 for name in ('count','product-count'):p.add_argument('--'+name,type=int,required=True)
 for name in ('exact','proof'):p.add_argument('--'+name,type=Path,required=True)
 main(p.parse_args())
