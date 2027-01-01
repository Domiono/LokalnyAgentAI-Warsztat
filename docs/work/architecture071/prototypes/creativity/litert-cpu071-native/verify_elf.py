"""Offline exact Android worker PIE and official LiteRT shared-library dependency/16KiB inspection; never executes ELF."""
import hashlib, json, pathlib, struct, sys, re
ALLOWED={'libc.so','libm.so','libdl.so','liblog.so','libandroid.so','libEGL.so','libGLESv3.so'}
PROOF=json.loads(pathlib.Path(__file__).with_name("actual-host-proof.json").read_text())
def verify(path, mode, kind):
    if mode not in ("arm64","emulator-x64"): raise ValueError("fixed target only")
    expected_machine=183 if mode=="arm64" else 62
    if kind not in ("worker","runtime"):raise ValueError("fixed kind only")
    expected_api=24 if kind=="runtime" else 28 if mode=="arm64" else 35
    p=pathlib.Path(path)
    if p.is_symlink() or not p.is_file() or not 1024<=p.stat().st_size<=200*1024**2:
        raise ValueError('file size/type')
    x=p.read_bytes()
    if x[:7]!=b'\x7fELF\x02\x01\x01': raise ValueError('not ELF64 little endian')
    fields=struct.unpack_from('<HHIQQQIHHHHHH',x,16)
    typ,mach,ver,entry,off,_,_,eh,ents,num,*_=fields
    if (typ,mach,ver,eh,ents)!=(3,expected_machine,1,64,56) or (kind=="worker" and not entry) or not 1<=num<=128 or off+ents*num>len(x):
        raise ValueError('not expected Android ET_DYN PIE')
    loads=[]; dynamic=[]; interps=[]; notes=[]
    for i in range(num):
        t,flags,o,v,pa,fs,ms,align=struct.unpack_from('<IIQQQQQQ',x,off+i*ents)
        if o+fs>len(x) or fs>ms and t==1: raise ValueError('segment bounds')
        if t==1:
            if align<16384 or align&(align-1) or (o-v)%align or flags&3==3 or not ms: raise ValueError('PT_LOAD alignment/WX')
            loads.append((o,v,fs,ms,flags,align))
        if t==2: dynamic.append((o,fs))
        if t==3: interps.append(x[o:o+fs])
        if t==4: notes.append((o,fs))
        if t==0x6474e551 and flags&1: raise ValueError('executable stack')
    if len(loads)<2 or len(dynamic)!=1:raise ValueError("load/dynamic")
    if kind=="worker" and (interps!=[b"/system/bin/linker64\0"] or not any(v<=entry<v+ms and flags&1 for o,v,fs,ms,flags,a in loads)):raise ValueError("worker interpreter/entry")
    if kind=="runtime" and interps:raise ValueError("shared runtime interpreter")
    # Android NT_VERSION note emitted by NDK CRT: note name Android, type=1, first u32 SDK.
    sdk=[]
    for o,sz in notes:
        end=o+sz
        while o+12<=end:
            ns,ds,nt=struct.unpack_from('<III',x,o);o+=12
            if ns>end-o or ((ns+3)&~3)>end-o: raise ValueError('bad note')
            name=x[o:o+ns];o+=(ns+3)&~3
            if ds>end-o or ((ds+3)&~3)>end-o: raise ValueError('bad note')
            if name==b'Android\0' and nt==1 and ds>=4: sdk.append(struct.unpack_from('<I',x,o)[0])
            o+=(ds+3)&~3
    if sdk!=[expected_api]: raise ValueError(f'Android SDK note {sdk}')
    o,sz=dynamic[0]
    if sz%16: raise ValueError('dynamic segment size')
    entries=[]
    for a in range(o,o+sz,16):
        t,v=struct.unpack_from('<qQ',x,a)
        if t==0:break
        entries.append((t,v))
    else: raise ValueError('unterminated dynamic table')
    def one(tag):
        vals=[v for t,v in entries if t==tag]
        if len(vals)!=1:return None
        return vals[0]
    straddr,strlen=one(5),one(10)
    if not straddr or not strlen: raise ValueError('missing dynstr')
    loc=[o+straddr-v for o,v,fs,ms,flags,a in loads if v<=straddr and straddr+strlen<=v+fs]
    if len(loc)!=1: raise ValueError('dynstr outside load')
    strings=x[loc[0]:loc[0]+strlen]
    deps=[]
    for t,v in entries:
        if t in (15,29,22):raise ValueError('rpath/runpath/textrel')
        if t==1:
            if v>=len(strings):raise ValueError('bad dependency')
            end=strings.find(b'\0',v)
            if end<0:raise ValueError('bad dependency terminator')
            deps.append(strings[v:end].decode('ascii'))
    allow=ALLOWED|({'libLiteRt.so'} if kind=='worker' else set())
    if not deps or 'libc.so' not in deps or len(deps)!=len(set(deps)) or not set(deps)<=allow:raise ValueError(f'dependencies {deps}')
    if kind=='worker' and 'libLiteRt.so' not in deps:raise ValueError('worker did not link real runtime')
    if kind=='runtime':
        expected=PROOF['libs']['arm64-v8a' if mode=='arm64' else 'x86_64']
        if hashlib.sha256(x).hexdigest()!=expected['sha256'] or len(x)!=expected['bytes'] or deps!=expected['needed']:raise ValueError('exact official runtime identity/dependency closure')
    return {'status':'PASS static inspection, execution pending','sha256':hashlib.sha256(x).hexdigest(),'bytes':len(x),'abi':'arm64-v8a' if mode=='arm64' else 'x86_64','api_note':expected_api,'load_align':[a for o,v,fs,ms,flags,a in loads],'needed':deps,'backend':'cpu'}
if __name__=='__main__':
    if len(sys.argv)!=4: raise SystemExit('ELF path, fixed mode, fixed kind only')
    print(json.dumps(verify(sys.argv[1],sys.argv[2],sys.argv[3]),sort_keys=True))
