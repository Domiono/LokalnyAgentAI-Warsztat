"""One fixed base, exact Debian dependency, exact runtime --version only."""
import json,os,pathlib,runpy,tempfile,hashlib,time
P=pathlib.Path
root=P(__file__).parent
base=runpy.run_path(str(root/'base_host.py'))
deb=runpy.run_path(str(root/'deb_host.py'))
acquire=runpy.run_path(str(root/'acquire_host.py'))
version=runpy.run_path(str(root/'version_host.py'))
model_acq=runpy.run_path(str(root/'model_acquire_host.py'))
model_stage=runpy.run_path(str(root/'model_host.py'))
need=base['need'];docker=base['docker']
def owner_artifact(folder,module):
    f=folder/module['NAME'];need(set(x.name for x in folder.iterdir())=={module['NAME']} and f.is_file() and not f.is_symlink(),'one exact artifact')
    st=f.stat();need(st.st_size==module['SIZE'] and st.st_nlink==1 and st.st_uid==os.getuid() and not st.st_mode&0o222,'artifact ownership')
    return f,st
def locked_cases():
    def read(name,expected):
        raw=(root/name).read_bytes();need(hashlib.sha256(raw).hexdigest()==expected,'locked blind corpus');return json.loads(raw)
    paired=read('paired-blind.json','c82a2dc3a43e2d25ca8dbc2979a4b8b2feefc6b805a6df134e79c03a491cd495')
    plans=read('planning-blind.json','56ea63801c6adb6b95aa3af7ba7b69f8c80056cb62aae4f78dfb1085d748337f')
    need(len(paired)==12 and len(plans)==8,'locked case count')
    result=[]
    for i in range(1,7):
        pair=[x for x in paired if x['id']==f'G-C{i:02d}']
        need(len(pair)==2 and {x['arm'] for x in pair}=={'A','B'},'locked pair')
        pair.sort(key=lambda x:x['arm'],reverse=i%2==0)
        for x in pair:result.append({'kind':'paired','id':x['id'],'arm':x['arm'],'messages':x['messages'],'seed':91+i})
    for i,x in enumerate(plans,1):
        need(x['id']==f'G-P{i:02d}','locked plan sequence');result.append({'kind':'plan','id':x['id'],'messages':x['messages'],'seed':91+i})
    return result
def main():
    for m in (base,deb,acquire,version,model_acq,model_stage):m['host_gate']()
    cases=locked_cases();d=None
    try:
        with tempfile.TemporaryDirectory(prefix='bob-granite-gomp-073-',dir=os.environ['RUNNER_TEMP']) as raw:
            d=P(raw);cfg=d/'docker-config';cfg.mkdir();os.environ['DOCKER_CONFIG']=str(cfg)
            IMAGE=base['IMAGE'];CONFIG=base['CONFIG'];prior=docker('image','inspect',IMAGE,check=False).returncode==0
            try:
                docker('pull','--platform=linux/amd64',IMAGE,timeout=90)
                im=json.loads(docker('image','inspect',IMAGE).stdout)[0]
                need(im['Id']==CONFIG and im['Architecture']=='amd64' and im['Os']=='linux','pinned image')
                result=base['stage']((root/'base_worker.py').read_text())
                print(json.dumps({'status':'BASE_ABI_INVENTORY_ONLY','proof':result},sort_keys=True),flush=True)
                b=result['worker']['proof'];expected=json.loads((root/'expected-base.json').read_text())
                need(b==expected and [n for n,r in b['libraries'].items() if not r['present']]==['libgomp.so.1'],'exact previous base and only GOMP missing')
                need(os.environ.get('REVIEWED_GRANITE_VERSION_RESEARCH_073')=='yes','separate review')
                dep_dir=d/'dependency';dep_dir.mkdir(mode=0o700)
                a=deb['stage']('acquire',(root/'deb_worker.py').read_text(),dep_dir);df,ds=owner_artifact(dep_dir,deb)
                print(json.dumps({'status':'PASS_EXACT_DEB_ACQUISITION','proof':a},sort_keys=True),flush=True)
                inv=deb['stage']('offline',(root/'deb_worker.py').read_text(),dep_dir)
                gomp=inv['worker']['proof'];need(gomp['deb_sha256']==deb['SHA'] and gomp['soname']=='libgomp.so.1' and not gomp['package_installed'] and not gomp['native_executed'],'exact dependency proof')
                need(owner_artifact(dep_dir,deb)[1].st_ino==ds.st_ino,'dependency unchanged')
                print(json.dumps({'status':'PASS_ACTUAL_GOMP_DEPENDENCY_INVENTORY','proof':inv},sort_keys=True),flush=True)
                owned=d/'owned';owned.mkdir(mode=0o700)
                first=acquire['stage']('acquire',(root/'acquire_worker.py').read_text(),owned);f,st=owner_artifact(owned,acquire)
                print(json.dumps({'status':'PASS_EXACT_PINNED_RUNTIME_ACQUISITION','proof':first},sort_keys=True),flush=True)
                second=version['stage']((root/'version_parent.py').read_text(),(root/'version_child.py').read_text(),f,df,gomp)
                need(owner_artifact(owned,acquire)[1].st_ino==st.st_ino and owner_artifact(dep_dir,deb)[1].st_ino==ds.st_ino,'artifacts unchanged')
                print(json.dumps({'status':'PASS_NATIVE_VERSION_ONLY_NO_MODEL','proof':second},sort_keys=True),flush=True)
                # Independent root-reviewed model acquisition authority, only
                # after exact runtime version and actual terminal acceptance.
                need(os.environ.get('REVIEWED_GRANITE_MODEL_RESEARCH_073')=='yes' and os.environ.get('REVIEWED_OLLAMA_REGISTRY_073')=='yes','explicit distinct registry study review')
                modeldir=d/'model';modeldir.mkdir(mode=0o700)
                ma=model_acq['stage']('acquire',(root/'model_acquire_worker.py').read_text(),modeldir)
                mf,ms=owner_artifact(modeldir,model_acq)
                print(json.dumps({'status':'PASS_EXACT_PINNED_MODEL_ACQUISITION','proof':ma},sort_keys=True),flush=True)
                start=time.monotonic();done=0
                for c in cases:
                    need(time.monotonic()-start<40*60,'overall model study deadline')
                    proof=model_stage['stage']((root/'model_parent.py').read_text(),(root/'model_child.py').read_text(),f,df,gomp,mf,c)
                    need(owner_artifact(modeldir,model_acq)[1].st_ino==ms.st_ino,'model artifact unchanged')
                    done+=1
                    print(json.dumps({'status':'ACCEPTED_BLIND_OUTPUT_NO_AUTHORITY','index':done,'proof':proof},ensure_ascii=False,sort_keys=True),flush=True)
                need(done==20,'all cases')
                print(json.dumps({'status':'PASS_REAL_GRANITE_BENCHMARK_TRANSPORT','outputs':done,'elapsed_seconds':round(time.monotonic()-start,3),'quality_scored':False,'model_authority':False}),flush=True)
            finally:
                if not prior:docker('image','rm',IMAGE,check=False)
    finally:
        if d is not None:
            need(not d.exists(),'private cleanup missing')
            print(json.dumps({'status':'PRIVATE_CLEANUP_VERIFIED','private_cleanup':True}),flush=True)
if __name__=='__main__':main()
