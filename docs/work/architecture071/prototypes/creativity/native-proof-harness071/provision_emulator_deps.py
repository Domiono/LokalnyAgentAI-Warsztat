#!/usr/bin/env python3
"""QA-only verified standard runner SDK emulator dependency closure; never installs globally."""
import hashlib,json,os,pathlib,re,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
MISSING=re.compile(r'^\s*([A-Za-z0-9._+-]+)\s+=>\s+not found\s*$',re.M)

def missing_names(output):
    found=set(MISSING.findall(output))
    if output.count('not found')!=len(MISSING.findall(output)):
        raise ValueError('unrecognized loader failure')
    return found

def choose(missing,packages,done):
    by_name={name:p['package'] for p in packages for name in p['sonames']}
    if missing-by_name.keys():raise ValueError('unreviewed missing dependency: '+repr(sorted(missing-by_name.keys())))
    wanted={by_name[n] for n in missing}
    if wanted&done:raise ValueError('pinned package still unresolved: '+repr(sorted(wanted&done)))
    return sorted(wanted)

def cmd(args,env=None):
    return subprocess.run(args,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=40,check=True).stdout

def unpack(p,base):
    target=base/(p['package']+'.deb'); assert not target.exists()
    subprocess.run(['curl','--fail','--silent','--show-error','--location','--proto','=https','--proto-redir','=https','--max-time','60','--max-filesize',str(p['bytes']),p['url'],'-o',str(target)],check=True,timeout=65)
    data=target.read_bytes();assert len(data)==p['bytes'] and hashlib.sha256(data).hexdigest()==p['sha256']
    for key,value in [('Package',p['package']),('Version',p['version']),('Architecture','amd64')]:
        assert cmd(['dpkg-deb','-f',str(target),key]).strip()==value
    # Trusted archive exact bytes, extract files only; no maintainer scripts/apt/daemon/sudo.
    subprocess.run(['dpkg-deb','-x',str(target),str(base)],check=True,timeout=30)
    target.unlink();print('verified scoped package',p['package'],p['version'],p['bytes'],p['sha256'],flush=True)

EXPECTED_EMULATOR_SHA='5c48296df39c35bad694a361312e3c9915e47d4061eed475b061c98625599173'
def scope(scratch,sdk,env):
    rid=env.get('GITHUB_RUN_ID','');attempt=env.get('GITHUB_RUN_ATTEMPT','')
    if not rid.isdigit() or attempt!='1' or not env.get('RUNNER_TEMP') or not env.get('ANDROID_HOME'):raise ValueError('standard runner scope')
    root=pathlib.Path(env['RUNNER_TEMP']).resolve();expected=root/f'bob-proofharness071-{rid}-{attempt}'
    if not root.is_dir() or root==pathlib.Path('/') or scratch!=expected or scratch.resolve()!=scratch or not scratch.is_dir() or scratch.is_symlink():raise ValueError('owned scratch scope')
    if sdk!=pathlib.Path(env['ANDROID_HOME']).resolve() or sdk.resolve()!=sdk or not sdk.is_dir() or sdk==scratch or sdk.is_relative_to(scratch):raise ValueError('standard SDK scope')

def label(path,scratch,sdk):
    if path.is_relative_to(sdk):return 'standard-sdk/'+path.relative_to(sdk).as_posix()
    if path.is_relative_to(scratch):return 'owned-scratch/'+path.relative_to(scratch).as_posix()
    raise ValueError('foreign loader path')

def identity(sdk):
    emulator=sdk/'emulator/emulator';props=sdk/'emulator/source.properties'
    if not emulator.is_file() or not props.is_file() or not emulator.resolve().is_relative_to(sdk):raise ValueError('standard emulator absent')
    if hashlib.sha256(emulator.read_bytes()).hexdigest()!=EXPECTED_EMULATOR_SHA:raise ValueError('exact standard emulator hash mismatch')
    fields=dict(line.split('=',1) for line in props.read_text().splitlines() if '=' in line)
    if fields.get('Pkg.Revision','').strip()!='37.3.10':raise ValueError('standard emulator revision mismatch')

def main():
    if len(sys.argv)!=3:raise ValueError('fixed arguments')
    scratch=pathlib.Path(sys.argv[1]); sdk=pathlib.Path(sys.argv[2]);scope(scratch,sdk,os.environ);identity(sdk)
    osrelease=pathlib.Path('/etc/os-release').read_text();assert 'ID=ubuntu' in osrelease.splitlines() and 'VERSION_ID="24.04"' in osrelease.splitlines() and os.uname().machine=='x86_64'
    base=scratch/'emulator-deps'; base.mkdir(mode=0o700)
    pins=json.loads((HERE/'emulator-deps-pins.json').read_text())['packages']; indexed={p['package']:p for p in pins};assert len(indexed)==len(pins)==11
    assert len({n for p in pins for n in p['sonames']})==sum(len(p['sonames']) for p in pins)
    pulse=base/'usr/lib/x86_64-linux-gnu'
    vendor=sdk/'emulator'; roots=[vendor/'emulator',vendor/'qemu/linux-x86_64/qemu-system-x86_64']
    # The chosen SwiftShader renderer and Qt are from the same exact pinned emulator archive.
    # Resolve bundled directories explicitly; do not admit arbitrary inherited library paths.
    libdirs=[vendor/'lib64',vendor/'lib64/qt/lib',vendor/'lib64/gles_swiftshader']
    assert all(p.is_dir() for p in libdirs)
    renderer=sorted((vendor/'lib64/gles_swiftshader').glob('*.so*'))
    assert any(p.name.startswith('libEGL.so') for p in renderer) and any(p.name.startswith('libGLESv2.so') for p in renderer)
    roots+=renderer
    for p in roots:
        assert p.is_file() and p.resolve().is_relative_to(vendor) and p.open('rb').read(4)==b'\x7fELF'
    # Always provision exact observed missing Pulse package; optional known closure only if ldd actually reports it.
    unpack(indexed['libpulse0'],base); done={'libpulse0'}
    env=dict(os.environ);env.pop('LD_PRELOAD',None);env['LC_ALL']='C';env['LD_LIBRARY_PATH']=os.pathsep.join(map(str,[pulse,pulse/'pulseaudio',*libdirs]))
    pulse_root=pulse/'libpulse.so.0';common=pulse/'pulseaudio/libpulsecommon-16.1.so'
    assert all(p.is_file() and p.resolve().is_relative_to(base) for p in (pulse_root,common));roots += [pulse_root,common]
    for _ in range(len(pins)+1):
        all_missing=set(); qemu=''
        for p in roots:
            output=cmd(['ldd',str(p)],env);print('loader closure:',label(p,scratch,sdk),'\n'+output,flush=True)
            if p==roots[1]:qemu=output
            all_missing|=missing_names(output)
        if not all_missing:
            assert re.search(r'^\s*libpulse\.so\.0\s+=>\s+'+re.escape(str(pulse_root))+r'\s+\(',qemu,re.M), 'qemu did not resolve scoped pinned Pulse'
            print('PASS actual ELF loader closure for official emulator/qemu/SwiftShader/Pulse; no global installation',flush=True);return
        for name in choose(all_missing,pins,done):
            unpack(indexed[name],base);done.add(name)
    raise RuntimeError('dependency closure exceeded fixed bound')

if __name__=='__main__':main()
