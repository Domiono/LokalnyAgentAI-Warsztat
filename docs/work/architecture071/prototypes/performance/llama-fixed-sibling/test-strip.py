import os,subprocess,tempfile,shutil,json
from pathlib import Path
from verify_strip import compare
def run(*a):return subprocess.check_output(a,stderr=subprocess.STDOUT)
def negative(a,b,label):
    try: compare(a,b)
    except AssertionError: return
    raise AssertionError('accepted '+label)
with tempfile.TemporaryDirectory() as t:
    d=Path(t);c=d/'fixture.c';c.write_text('#include <stdio.h>\nint main(void){puts("exact synthetic ELF output");return 0;}\n')
    orig=d/'fixture';padded=d/'padded';debug=d/'debug-padding';out=d/'stripped'
    run('gcc','-g','-fPIE','-pie',str(c),'-o',str(orig))
    with debug.open('wb') as f:f.truncate(130*1024*1024)
    run('objcopy','--add-section','.debug_padding='+str(debug),str(orig),str(padded))
    run('strip','--strip-debug','-o',str(out),str(padded))
    r=compare(padded,out)
    assert r['before_bytes']>128*1024**2 and r['after_bytes']<=128*1024**2
    assert run(str(padded))==run(str(out))==b'exact synthetic ELF output\n'
    # Actual mapped data mutation (avoid headers).
    bad=d/'changed';shutil.copyfile(out,bad)
    code=next(x for x in r['loads'] if x['flags']&1)
    with bad.open('r+b') as f:f.seek(code['offset']+16);v=f.read(1);f.seek(-1,1);f.write(bytes([v[0]^1]))
    negative(padded,bad,'mapped bytes')
    shutil.copyfile(out,bad)
    with bad.open('r+b') as f:f.seek(64+4);v=f.read(1);f.seek(-1,1);f.write(bytes([v[0]^1]))
    negative(padded,bad,'program header')
    negative(padded,padded,'size ceiling')
    negative(out,out,'unchanged/no debug reduction')
    print(json.dumps({'actual_local_linux_ELF':r,'same_stdout':True,'negative_cases':4,'tool':'GNU strip (not NDK llvm-strip)'},sort_keys=True))
