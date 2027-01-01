"""One-shot reviewed QA source projection; never edit original checkout or Git ref."""
import hashlib,json,pathlib,re,shutil,subprocess,sys
repo=pathlib.Path(sys.argv[1]).resolve(strict=True);dest=pathlib.Path(sys.argv[2]).resolve();outside=pathlib.Path(sys.argv[3]).resolve()
before,after,parent,parent_tree,package_sha=sys.argv[4:]
base="a27654992c22dfbb2e24ee605e3397552c94cb34";base_tree="05a66b822b13419df834b9cde7addc6b40867213"
prefix="qa-work/local-menu072"
workflow=".github/workflows/bob-local-menu072-native-windows.yml";marker="qa-work/pracus-local-menu072-native-windows.txt"
def git(*a):return subprocess.check_output(["git","-C",str(repo),*a],timeout=90)
def rev(x):return git("rev-parse",x).decode().strip()
def need(x,msg):
    if not x:raise RuntimeError(msg)
sha=lambda b:hashlib.sha256(b).hexdigest()
need(all(re.fullmatch("[a-f0-9]{40}",v) for v in (before,after,parent,parent_tree)) and re.fullmatch("[a-f0-9]{64}",package_sha),"unresolved reviewed pins")
need(before==parent and rev("HEAD")==after and rev("HEAD^")==parent and rev("HEAD^^")==base,"unexpected source chain")
need(rev(base+"^{tree}")==base_tree and rev(parent+"^{tree}")==parent_tree,"unexpected reviewed tree")
def delta(a,b):
    rows=git("diff","--no-renames","--name-status","-z",a,b).split(b"\0")
    need(rows[-1]==b"" and len(rows)%2==1,"delta framing")
    return {(rows[i].decode("ascii"),rows[i+1].decode("utf8")) for i in range(0,len(rows)-1,2)}
need(delta(parent,after)=={("A",workflow),("A",marker)},"activation must add exactly workflow and marker")
need(git("cat-file","blob",after+":"+marker)==b"root-reviewed-one-shot-stage4-manual-menu072\n","marker bytes")
manifest_blob=git("cat-file","blob",parent+":"+prefix+"/manifest.sha256")
need(sha(manifest_blob)==package_sha,"exact QA package manifest mismatch")
entries={}
for line in manifest_blob.decode("ascii").splitlines():
    digest,name=line.split("  ",1);p=pathlib.PurePosixPath(name)
    need(re.fullmatch("[a-f0-9]{64}",digest) and not p.is_absolute() and p.as_posix()==name and all(x not in ("",".","..") and ":" not in x and "\\" not in x for x in p.parts),"unsafe package path")
    need(name not in entries,"duplicate package path");entries[name]=digest
need(delta(base,parent)=={("A",prefix+"/"+p) for p in set(entries)|{"manifest.sha256"}},"QA-only parent delta mismatch")
helper=git("cat-file","blob",base+":qa-work/geometry070/materialize_git_tree070.py")
need(sha(helper)=="5e2d0303c56c3e80448e76e25361909f332bc3ca4e43e87ca81e62de1e9cf9d4","exact existing materializer")
subprocess.run([sys.executable,"-c",helper.decode("utf8"),str(repo),str(dest),after],check=True,timeout=240)
source=dest/prefix
actual={p.relative_to(source).as_posix():sha(p.read_bytes()) for p in source.rglob("*") if p.is_file()}
need(actual=={**entries,"manifest.sha256":package_sha},"QA manifest/proof mismatch")
need(not outside.exists() and outside.parent.is_dir(),"outside fresh package")
shutil.copytree(source,outside)
shutil.rmtree(source)
for name in (workflow,marker):(dest/name).unlink()
subprocess.run([sys.executable,str(outside/"apply_overlay072.py"),str(dest)],check=True,timeout=120)
print(json.dumps({"status":"PASS exact reviewed QA-only overlay","base":base,"parent":parent,"activation":after,"package_sha256":package_sha,"unchanged_worktree":True,"product_paths_in_disposable_copy_only":7},sort_keys=True))
