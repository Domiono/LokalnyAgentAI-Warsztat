"""Diagnosed packaging-only fix: reject all changes to mapped runtime bytes."""
import hashlib,json,mmap,struct,sys
from pathlib import Path
MIB=1024**2
def digest(m):
    return hashlib.sha256(m).hexdigest()
def elf(m):
    assert m[:7]==b'\x7fELF\x02\x01\x01'
    e=struct.unpack_from('<16sHHIQQQIHHHHHH',m)
    assert e[1]==3 and e[2] in (62,183) and e[4]>0 and e[8]==64 and e[9]==56 and e[10]>0
    assert e[11]==64 and 0<e[12]<=4096 and 0<e[13]<e[12]
    assert e[5]+e[10]*e[9]<=len(m) and e[6]+e[11]*e[12]<=len(m)
    ph=[struct.unpack_from('<IIQQQQQQ',m,e[5]+i*e[9]) for i in range(e[10])]
    sections=[struct.unpack_from('<IIQQQQIIQQ',m,e[6]+i*e[11]) for i in range(e[12])]
    names=sections[e[13]]; ns,no=names[5],names[4]
    assert 0<ns<=MIB and no+ns<=len(m)
    strings=m[no:no+ns]; debug=[]
    for s in sections:
        assert 0<=s[0]<len(strings) and (s[1]==8 or s[4]+s[5]<=len(m))
        name=strings[s[0]:strings.index(b'\0',s[0])]
        if name.startswith((b'.debug_',b'.zdebug_')):
            assert not s[2]&2, 'debug section allocated'
            assert s[1]!=8
            for t,flags,o,va,pa,fs,ms,align in ph:
                if t==1: assert s[4]+s[5]<=o or s[4]>=o+fs, 'debug inside runtime load'
            debug.append((name.decode('ascii'),s[5]))
    return e,ph,debug
def normalized(chunk,offset):
    b=bytearray(chunk)
    # e_shoff, e_shnum, e_shstrndx are the only allowed bookkeeping changes.
    for a,z in ((40,48),(60,64)):
        lo,hi=max(a,offset),min(z,offset+len(b))
        if lo<hi:b[lo-offset:hi-offset]=b'\0'*(hi-lo)
    return bytes(b)
def compare(before,after):
    a,b=Path(before),Path(after)
    assert 0<b.stat().st_size<=128*MIB
    assert b.stat().st_size<a.stat().st_size<=256*MIB
    with a.open('rb') as fa,b.open('rb') as fb,mmap.mmap(fa.fileno(),0,access=mmap.ACCESS_READ) as x,mmap.mmap(fb.fileno(),0,access=mmap.ACCESS_READ) as y:
        ae,ap,ad=elf(x);be,bp,bd=elf(y)
        assert normalized(x[:64],0)==normalized(y[:64],0),'ELF header differs'
        assert ap==bp,'program headers differ'
        assert ad and not bd,'debug sections not removed'
        assert sum(size for _,size in ad)>0
        loads=[]
        for t,flags,o,va,pa,fs,ms,align in ap:
            assert o+fs<=len(x) and o+fs<=len(y)
            if t!=1:continue
            assert fs<=ms and not (flags&3)==3
            sh=hashlib.sha256()
            for offset in range(o,o+fs,MIB):
                end=min(o+fs,offset+MIB)
                before_chunk=normalized(x[offset:end],offset);after_chunk=normalized(y[offset:end],offset)
                assert before_chunk==after_chunk,'mapped runtime bytes differ'
                sh.update(before_chunk)
            loads.append(dict(offset=o,bytes=fs,vaddr=va,memsz=ms,alignment=align,flags=flags,normalized_sha256=sh.hexdigest()))
        assert loads
        return dict(before_bytes=len(x),after_bytes=len(y),before_sha256=digest(x),after_sha256=digest(y),debug_sections_before=ad,debug_sections_after=bd,mapped_loads_identical=True,loads=loads)
if __name__=='__main__':print(json.dumps(compare(*sys.argv[1:]),sort_keys=True,indent=2))
