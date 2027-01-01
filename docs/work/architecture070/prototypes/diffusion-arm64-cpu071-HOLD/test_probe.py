"""Actual host ELF negative and bounded child resource tests; synthetic ARM64 structure only."""
import hashlib, json, os, pathlib, signal, struct, subprocess, sys, tempfile, time
from verify_elf import verify
def fixture():
    # Deliberately non-executable structural fixture, never a compiled ARM binary.
    x=bytearray(0x4100)
    x[:16]=b'\x7fELF\x02\x01\x01'+b'\0'*9
    struct.pack_into('<HHIQQQIHHHHHH',x,16,3,183,1,0x100,64,0,0,64,56,5,0,0,0)
    def ph(i,t,f,o,v,fs,ms,a):struct.pack_into('<IIQQQQQQ',x,64+i*56,t,f,o,v,v,fs,ms,a)
    ph(0,1,5,0,0,0x1000,0x1000,16384)
    ph(1,1,6,0x4000,0x4000,0x100,0x100,16384)
    ph(2,2,6,0x4000,0x4000,64,64,8)
    interp=b'/system/bin/linker64\0';ph(3,3,4,0x380,0x380,len(interp),len(interp),1);x[0x380:0x380+len(interp)]=interp
    note=struct.pack('<III',8,4,1)+b'Android\0'+struct.pack('<I',28)
    ph(4,4,4,0x3c0,0x3c0,len(note),len(note),4);x[0x3c0:0x3c0+len(note)]=note
    dyn=b''.join(struct.pack('<qQ',t,v) for t,v in ((5,0x4080),(10,9),(1,1),(0,0)))
    x[0x4000:0x4040]=dyn;x[0x4080:0x4089]=b'\0libc.so\0'
    return x
def child(kind):
    if kind=='short': code='import time; x=bytearray(24*1024*1024); time.sleep(.15)'
    elif kind=='large':code='import time; x=bytearray(96*1024*1024); time.sleep(10)'
    else:code='import time; time.sleep(10)'
    p=subprocess.Popen([sys.executable,'-I','-c',code],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
    t=time.monotonic();peak=0;reason='exit'
    while p.poll() is None:
        try:
            status=pathlib.Path(f'/proc/{p.pid}/status').read_text()
            for l in status.splitlines():
                if l.startswith('VmRSS:'):peak=max(peak,int(l.split()[1]))
        except FileNotFoundError:pass
        elapsed=time.monotonic()-t
        if peak>64*1024: reason='rss';break
        if elapsed>.4: reason='timeout';break
        time.sleep(.01)
    if reason!='exit':
        os.killpg(p.pid,signal.SIGKILL)
    rc=p.wait(timeout=2)
    assert (reason,rc)=={'short':('exit',0),'large':('rss',-9),'wait':('timeout',-9)}[kind]
    assert p.poll() is not None
    return {'scenario':kind,'peak_sampled_rss_kib':peak,'elapsed_ms':round((time.monotonic()-t)*1000),'reason':reason,'returncode':rc}
def main():
    with tempfile.TemporaryDirectory() as d:
        path=pathlib.Path(d)/'fixture'
        b=fixture();path.write_bytes(b);assert verify(path)['api_note']==28
        for offset,fmt,val in [(18,'<H',62),(16,'<H',2),(64+48,'<Q',4096),(64+4,'<I',7),(0x3d4,'<I',35),(0x4000+32,'<q',29)]:
            x=bytearray(b);struct.pack_into(fmt,x,offset,val);path.write_bytes(x)
            try:verify(path)
            except ValueError:pass
            else:raise AssertionError((offset,fmt,val))
        path.write_bytes(b[:-100])
        try:verify(path)
        except ValueError:pass
        else:raise AssertionError('truncated')
        try:verify(pathlib.Path('/bin/true'))
        except ValueError:pass
        else:raise AssertionError('actual host x86 ELF accepted')
    print(json.dumps({'status':'PASS host synthetic resource + static parser tests ONLY','structural_fixture_positive':1,'negative_elf':8,'actual_resource_tests':[child('short'),child('large'),child('wait')]},sort_keys=True))
if __name__=='__main__':main()
