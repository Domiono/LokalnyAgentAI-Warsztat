import sys,pathlib,subprocess,runpy,io,json,time,resource
from PIL import Image
P=pathlib.Path(__file__).parent
IMAGE=(P/'../images').resolve()
sys.path.insert(0,str(IMAGE))
scope=runpy.run_path(str(IMAGE/'benchmark.py'))
ref=scope['ref'];cases=scope['cases'];inspect_raw=scope['inspect_raw']
def run(raw):
    t=time.monotonic();p=subprocess.run(['java','-Xmx32m','-cp',str(P/'classes'),'pl.localagent.ai.ImageOutputGate070'],input=raw,capture_output=True,timeout=10)
    return p,round(time.monotonic()-t,4)
def positive(raw):
    r=inspect_raw(raw);p,seconds=run(raw);assert p.returncode==0,p.stdout+p.stderr
    # Match exact Python numeric/RGB receipt; only elapsed includes JVM startup.
    expected=f"{r['status']} {r['byte_sha256']} {r['rgb_sha256']} {r['channels']} {r['pixel_count']} {r['min_rgb']} {r['max_rgb']} {r['luma_stddev']:.3f} prompt_adherence=unverified photorealism=unverified authentic_photo=false"
    assert p.stdout.decode().strip()==expected,(p.stdout,expected)
    print('JVM_EXACT',expected,'elapsed',seconds,flush=True)
positive(ref)
b=io.BytesIO()
with Image.open(io.BytesIO(ref)) as im:im.convert('RGBA').save(b,format='PNG')
positive(b.getvalue())
for name,raw in cases.items():
    p,seconds=run(raw)
    if name=='constant_rgb':assert p.returncode==0 and p.stdout.startswith(b'content_hold ')
    else:assert p.returncode==2 and p.stdout.startswith(b'held ')
    print('JVM_HELD',name,p.stdout.decode().strip().split(' ')[0],seconds,flush=True)
# Ensure malformed huge input is bounded before scan.
p,seconds=run(bytes(8*1024*1024+1));assert p.returncode==2 and b'FILE_SIZE' in p.stdout
print('JVM_HELD oversized',seconds,flush=True)
print('JVM exact 2 valid, 11 held; child process RSS peak KiB',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,flush=True)
