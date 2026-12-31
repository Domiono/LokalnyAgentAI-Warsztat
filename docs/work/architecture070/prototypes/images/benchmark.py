"""Independent actual renderer reference versus corrupt PNG cases; never a model result."""
import io,json,time,resource,hashlib,struct,zlib,sys,tempfile
from pathlib import Path
from PIL import Image
from photo_jobs import verify_png as old_verify
from image_output_gate import inspect_raw,inspect_file
P=Path(__file__).parent
def png(w,h,color,typ='RGB'):
    b=io.BytesIO();Image.new(typ,(w,h),color).save(b,format='PNG');return b.getvalue()
def chunks(raw):
    i=8
    while i<len(raw):
        n=struct.unpack_from('>I',raw,i)[0];yield i,n,raw[i+4:i+8];i+=12+n
def chunk(kind,data):
    return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
def replace_idat(raw,data):
    out=bytearray(raw[:8]);seen=False
    for i,n,k in chunks(raw):
        if k==b'IDAT':
            if not seen:out+=chunk(k,data);seen=True
        else:out+=raw[i:i+12+n]
    return bytes(out)
def held(raw):
    try:r=inspect_raw(raw)
    except ValueError as e:return str(e)
    assert r['status']=='content_hold',r
    return r['reason']
ref=(P/'reference.png').read_bytes()
t=time.monotonic();r=inspect_raw(ref);elapsed=round(time.monotonic()-t,4)
assert r['status']=='candidate' and r['prompt_adherence']==r['photorealism']=='unverified' and not r['authentic_photo']
with Image.open(io.BytesIO(ref)) as im:
    im.load();assert im.size==(512,512);assert hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()==r['rgb_sha256']
print('VALID_RENDER',json.dumps(r,sort_keys=True),'seconds',elapsed,flush=True)
# Opaque RGBA exact RGB identity supported and independently confirmed.
b=io.BytesIO()
with Image.open(io.BytesIO(ref)) as im:im.convert('RGBA').save(b,format='PNG')
rgba=inspect_raw(b.getvalue());assert rgba['status']=='candidate' and rgba['rgb_sha256']==r['rgb_sha256']
print('OPAQUE_RGBA exact RGB PASS',flush=True)
idx=next(i for i,n,k in chunks(ref) if k==b'IDAT');crc_bad=bytearray(ref);crc_bad[idx+8]^=1
cases={'truncated':ref[:80],'crc_bad':bytes(crc_bad),'wrong_dimensions':png(511,512,(10,20,30)),
       'invalid_deflate':replace_idat(ref,b'bad deflate'),'empty_idat':replace_idat(ref,b''),
       'transparent':png(512,512,(10,20,30,0),'RGBA'),'partial_alpha':png(512,512,(10,20,30,128),'RGBA'),
       'constant_rgb':png(512,512,(10,20,30)),'trailing_bytes':ref+b'extra',
       'gray_profile':png(512,512,50,'L')}
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'fixture.png';old_accepted=0
    for name,b in cases.items():
        p.write_bytes(b)
        try:old_verify(p);old='ACCEPTED';old_accepted+=1
        except ValueError:old='HELD'
        print('HELD',name,'old='+old,'new='+held(b),flush=True)
    p.write_bytes(ref);assert inspect_file(p)==r
    link=Path(d)/'link.png';link.symlink_to(p)
    try:inspect_file(link)
    except ValueError as e:assert str(e)=='FILE_TYPE'
    else:raise AssertionError('symlink accepted')
print('TOTAL',len(cases),'invalid held; old accepted',old_accepted,'peak_rss_kb',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
