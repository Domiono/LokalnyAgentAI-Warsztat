"""One reviewed official archive at a time; all vendor size/SHA1 verified before extract.
Observed SHA256 recorded. No model files, no sdkmanager license acceptance, no public artifact.
"""
import hashlib,json,os,pathlib,re,stat,subprocess,sys,zipfile,shutil
P=json.loads(pathlib.Path(__file__).with_name('android-sdk-pins.json').read_text())
def sha(path,algorithm):
    with path.open('rb') as f:return hashlib.file_digest(f,algorithm).hexdigest()
def check_archive(archive,p):
    if not archive.is_file() or archive.is_symlink() or archive.stat().st_size!=p['bytes'] or sha(archive,'sha1')!=p['official_sha1']:
        raise ValueError('official archive integrity')
    digest=sha(archive,'sha256')
    print('official SDK archive',p['name'],'bytes',p['bytes'],'vendor SHA1',p['official_sha1'],'observed SHA256',digest,flush=True)
def unpack(archive,staging,p):
    # Official archive verified externally before use; inspect central directory for path safety.
    with zipfile.ZipFile(archive) as z:
        entries=z.infolist()
        if not 1<=len(entries)<=50000 or sum(i.file_size for i in entries)>p['max_unpacked'] or sum(i.file_size for i in entries)+512*1024**2>shutil.disk_usage(archive.parent).free:
            raise ValueError('archive expansion bound')
        names=set();links={}
        for i in entries:
            raw=i.filename
            parts=pathlib.PurePosixPath(raw).parts
            if not parts or raw.rstrip('/')!='/'.join(parts) or raw.startswith(('/', '\\')) or '\\' in raw or any(x in ('.','..') for x in parts) or ':' in parts[0] or raw in names or i.flag_bits&1:
                raise ValueError('archive path or encryption')
            names.add(raw)
            mode=(i.external_attr>>16)&0xffff
            if stat.S_ISLNK(mode):
                target=z.read(i).decode('utf-8')
                if not target or target.startswith(('/', '\\')) or '\\' in target:
                    raise ValueError('unsafe symlink target')
                stack=list(parts[:-1])
                for x in pathlib.PurePosixPath(target).parts:
                    if x=='..':
                        if not stack:raise ValueError('escaping symlink')
                        stack.pop()
                    elif x!='.':stack.append(x)
                if not stack or stack[0]!=parts[0]:raise ValueError('outside archive root')
                links[raw.rstrip('/')]=target
            elif stat.S_IFMT(mode) not in (0,stat.S_IFREG,stat.S_IFDIR):
                raise ValueError('unsupported file kind')
        for raw in names:
            parts=pathlib.PurePosixPath(raw).parts
            if any('/'.join(parts[:n]) in links for n in range(1,len(parts))):
                raise ValueError('archive symlink used as parent')
        roots={pathlib.PurePosixPath(n).parts[0] for n in names}
        if len(roots)!=1:raise ValueError('ambiguous archive top-level')
    staging.mkdir(mode=0o700)
    subprocess.run(['timeout','-k','5s','240s','unzip','-q',str(archive),'-d',str(staging)],check=True)
    root=staging/next(iter(roots));root_res=root.resolve()
    if not root.is_dir() or root.is_symlink():raise ValueError('invalid archive root')
    for f in root.rglob('*'):
        if f.is_symlink() and not f.resolve().is_relative_to(root_res):raise ValueError('actual extracted symlink escapes')
    props=root/'source.properties'
    if not props.is_file():raise ValueError('missing source properties')
    fields=dict(line.split('=',1) for line in props.read_text().splitlines() if '=' in line)
    if fields.get('Pkg.Revision','').strip()!=p['revision']:raise ValueError('wrong official package revision')
    if p['name']=='platform' and fields.get('AndroidVersion.ApiLevel')!='35':raise ValueError('wrong platform SDK')
    if p['name']=='system-image' and (fields.get('AndroidVersion.ApiLevel')!='35' or fields.get('SystemImage.Abi')!='x86_64' or fields.get('SystemImage.TagId')!='google_apis'):
        raise ValueError('wrong system image')
    return root
def provision(scratch):
    scratch=pathlib.Path(scratch).resolve()
    sdk=scratch/'sdk';sdk.mkdir(mode=0o700)
    for p in P['archives']:
        archive=scratch/(p['name']+'.zip');stage=scratch/(p['name']+'-extract')
        if archive.exists() or stage.exists():raise ValueError('scratch collision')
        command=['curl','--fail','--location','--proto','=https','--proto-redir','=https','--max-time','300','--max-filesize',str(p['bytes']),p['url'],'-o',str(archive)]
        subprocess.run(command,check=True)
        check_archive(archive,p);root=unpack(archive,stage,p)
        dest=sdk/p['destination']
        if dest.exists():raise ValueError('duplicate SDK target')
        dest.parent.mkdir(parents=True,exist_ok=True)
        root.rename(dest);stage.rmdir();archive.unlink()
        props=(dest/'source.properties').read_text()
        print('verified SDK revision',p['name'],p['revision'],flush=True)
    jar=sdk/'platforms/android-35/android.jar'
    if sha(jar,'sha256')!=P['platform_jar_sha256']:raise ValueError('actual Android platform 35 jar pin')
    print('PASS exact SDK archive vendor checks + actual platform jar pin',flush=True)
if __name__=='__main__':provision(sys.argv[1])
