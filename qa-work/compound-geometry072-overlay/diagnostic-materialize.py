"""Android-only diagnostic: exact previously materialized product overlay + one QA script."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path,PurePosixPath
BASE='06a4453d88844f3fd8e9092c0d3f667f1b8ef180'
FIRST='a81d15ecf54ee8d1f965f44bcddfbd86e394794c'
PARENT='9165e84008dbe472d84ad652be084adc80eaa8ba'
BRANCH='refs/heads/bob/compound-geometry072-native-input-diag-probe'
PREFIX='qa-work/compound-geometry072-overlay/'
MARKER='qa-work/compound-geometry072-native-input-diag-probe.txt'
WORKFLOW='.github/workflows/bob-compound-geometry072-native-input-diag-probe.yml'
DIAG=PREFIX+'android_compound_diagnostic072.py'
DIAG_DEST='qa-work/geometry072/android_compound_diagnostic072.py'
DIAG_SHA='9b9dc5ee2deeeff618307e61139b85c2577db5dc0c237f6a5019e213376e7c73'
PRIOR_MATERIALIZER_SHA='df9bc4998f4323e0c030bc95c4a5f5836993766a7031f640472828d6f13fa711'
OVERLAY_SHA='3359b750b135b210aeac6749cc6d2e9b08a503289040671de22f69b976c872e6'
DIAG_OVERLAY_SHA='4b68e5f5b56efcf392ada7953d6d3fe0b0ef22ac160f1afda75faf46d701f41a'
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.PIPE,timeout=90)
def blob(repo,ref):return git(repo,'cat-file','blob',ref)
def manifest(m):return (json.dumps(m,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode('utf-8')
def add_diagnostic(dest,old,raw):
 need(len(old)==5401 and sha(manifest(old))==OVERLAY_SHA,'prior exact overlay');need(sha(raw)==DIAG_SHA and DIAG_DEST not in old,'exact separate diagnostic source')
 p=dest.joinpath(*PurePosixPath(DIAG_DEST).parts);need(not p.exists() and p.parent.is_dir(),'fresh diagnostic QA path');p.write_bytes(raw)
 expected=dict(old);expected[DIAG_DEST]=DIAG_SHA;actual={}
 for f in dest.rglob('*'):
  need(not f.is_symlink(),'symlink in diagnostic overlay')
  if f.is_file():actual[f.relative_to(dest).as_posix()]=sha(f.read_bytes())
 need(actual==expected and len(actual)==5402 and sha(manifest(actual))==DIAG_OVERLAY_SHA,'exact diagnostic overlay readback');return actual

def main(repo,dest,head):
 repo=Path(repo).resolve(strict=True);dest=Path(dest).resolve();need(not dest.exists() and dest.parent.is_dir() and repo not in dest.parents,'isolated empty output required')
 need(os.environ.get('GITHUB_REPOSITORY')=='Domiono/LokalnyAgentAI-Warsztat' and os.environ.get('GITHUB_REF')==BRANCH and os.environ.get('GITHUB_RUN_ATTEMPT')=='1' and os.environ.get('GITHUB_SHA')==head and re.fullmatch('[a-f0-9]{40}',head),'one-shot source scope')
 event=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_bytes());need(event.get('before')==PARENT and event.get('after')==head and event.get('ref')==BRANCH and event.get('created') is False and event.get('forced') is False and event.get('deleted') is False and event.get('repository',{}).get('private') is False,'exact non-created, non-forced public push event')
 need(git(repo,'rev-parse','HEAD').strip().decode()==head and git(repo,'rev-list','--parents','-n1',head).decode().split()==[head,PARENT] and git(repo,'rev-list','--parents','-n1',PARENT).decode().split()==[PARENT,FIRST] and git(repo,'rev-list','--parents','-n1',FIRST).decode().split()==[FIRST,BASE],'exact parent chain')
 before=git(repo,'status','--porcelain','--untracked-files=no');delta=git(repo,'diff','--name-status','--no-renames',PARENT,head).decode().splitlines();want={MARKER,WORKFLOW,DIAG,PREFIX+'diagnostic-materialize.py'};need(len(delta)==4 and set(delta)=={'A\t'+n for n in want},'only four new diagnostic QA additions')
 # Reuse exactly the previous actual independently verified QA materializer,
 # only its pure raw-Git/overlay helpers, not its old one-shot activation guard.
 prior_raw=blob(repo,PARENT+':'+PREFIX+'materialize.py');need(sha(prior_raw)==PRIOR_MATERIALIZER_SHA and prior_raw==blob(repo,head+':'+PREFIX+'materialize.py'),'unchanged audited prior materializer')
 ns={'__name__':'prior_overlay_helper'};exec(compile(prior_raw,'exact-prior-overlay-helper','exec'),ns)
 rows=ns['checked_map'](blob(repo,head+':'+PREFIX+'copy-map.json'));payloads={PREFIX+'payload/'+x.get('copy',x.get('patch')) for x in rows};prior_paths=payloads|{PREFIX+'copy-map.json',PREFIX+'materialize.py','qa-work/compound-geometry072-native-probe.txt','.github/workflows/bob-compound-geometry072-native-probe.yml','qa-work/compound-geometry072-native-ui-probe.txt','.github/workflows/bob-compound-geometry072-native-ui-probe.yml'}
 old=git(repo,'diff','--name-status','--no-renames',BASE,PARENT).decode().splitlines();need(len(old)==23 and set(old)=={'A\t'+n for n in prior_paths},'exact original 23 QA-only paths')
 all_delta=git(repo,'diff','--name-status','--no-renames',BASE,head).decode().splitlines();need(len(all_delta)==27 and set(all_delta)=={'A\t'+n for n in prior_paths|want},'exact cumulative QA-only scope')
 b=ns['extract'](repo,BASE,dest);previous=ns['apply_overlay'](dest,b,rows,lambda n:blob(repo,head+':'+PREFIX+'payload/'+n));need(sha(manifest(previous))==OVERLAY_SHA,'exact previously proven overlay')
 actual=add_diagnostic(dest,previous,blob(repo,head+':'+DIAG));need(git(repo,'rev-parse','HEAD').strip().decode()==head and git(repo,'status','--porcelain','--untracked-files=no')==before,'checkout changed')
 print(json.dumps({'status':'PASS_EXACT_DISPOSABLE_DIAGNOSTIC_OVERLAY','head':head,'parent':PARENT,'base':BASE,'base_tree':git(repo,'rev-parse',BASE+'^{tree}').strip().decode(),'base_paths':len(b),'base_manifest_sha256':ns['BASE_MAP'],'prior_overlay_paths':len(previous),'prior_overlay_manifest_sha256':OVERLAY_SHA,'diagnostic_overlay_paths':len(actual),'diagnostic_overlay_manifest_sha256':DIAG_OVERLAY_SHA,'diagnostic_sha256':DIAG_SHA,'new_qa_paths':len(delta),'all_prior_payloads_unchanged':True,'checkout_unchanged':True},sort_keys=True),flush=True)
if __name__=='__main__':main(*sys.argv[1:])
