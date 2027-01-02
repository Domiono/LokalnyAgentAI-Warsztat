"""One-shot source-only parent + exact activation diff guard, platform independent."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
def git(*a):return subprocess.check_output(['git',*a])
def s(*a):return git(*a).decode().strip()
def sha(b):return hashlib.sha256(b).hexdigest()
base='74897611ee3386a0f5687c84139ffe57f291493c';tree='d0d836e35a577ef6ee0ebe4c7872d0792f2a841d'
mode=sys.argv[1];assert mode in ('android','windows')
parent=os.environ['REVIEWED_PARENT'];ptree=os.environ['REVIEWED_TREE'];after=os.environ['GITHUB_SHA']
assert re.fullmatch('[a-f0-9]{40}',parent) and re.fullmatch('[a-f0-9]{40}',ptree)
assert os.environ['BEFORE']==parent and os.environ['AFTER']==after and s('rev-parse','HEAD')==after and s('rev-parse','HEAD^')==parent and s('rev-parse','HEAD^^')==base
assert s('rev-parse',base+'^{tree}')==tree and s('rev-parse',parent+'^{tree}')==ptree
marker=f'qa-work/pracus-pending-health074-{mode}.txt';workflow=f'.github/workflows/bob-pending-health074-{mode}.yml'
def delta(a,b):
 raw=git('diff','--name-status','--no-renames','-z',a,b).split(b'\0');assert raw[-1]==b'' and len(raw)%2==1
 return sorted(zip((x.decode() for x in raw[:-1:2]),(x.decode() for x in raw[1:-1:2])))
assert delta(parent,after)==sorted([('A',marker),('A',workflow)])
manifest=git('cat-file','blob',parent+':'+here.relative_to(Path.cwd().resolve()).as_posix()+'/manifest.sha256')
assert sha(manifest)==os.environ['QA_MANIFEST_SHA']
files=[]
for line in manifest.decode().splitlines():
 expected,rel=line.split('  ',1);assert re.fullmatch('[a-f0-9]{64}',expected) and not Path(rel).is_absolute() and '..' not in Path(rel).parts
 path=here.relative_to(Path.cwd().resolve()).as_posix()+'/'+rel
 assert sha(git('cat-file','blob',parent+':'+path))==expected;files.append(path)
files.append(here.relative_to(Path.cwd().resolve()).as_posix()+'/manifest.sha256')
assert delta(base,parent)==sorted(('A',p) for p in files)
assert sha(git('cat-file','blob',after+':'+marker))==os.environ['MARKER_SHA']
assert not git('diff','--name-only',base,after,'--','bob-android','bob-python').strip()
Path('result').mkdir(exist_ok=True)
Path('result/source.txt').write_text(after+'\n');Path('result/source-parent.txt').write_text(parent+'\n')
Path('result/source-proof.txt').write_text(json.dumps({'base':base,'tree':tree,'parent':parent,'parent_tree':ptree,'source_paths':len(files),'activation_paths':2,'manifest':sha(manifest)},sort_keys=True)+'\n')
print('PASS exact source-only parent, activation and native product unchanged')
