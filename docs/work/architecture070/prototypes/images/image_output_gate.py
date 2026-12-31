"""Prototype: strict independent output validity, not semantic or aesthetic verification."""
import hashlib,math,stat,zlib
from pathlib import Path
from png_alpha056 import scan
MAX=8*1024*1024
def inspect_raw(raw,expected=(512,512)):
    if not isinstance(raw,bytes) or not 33<=len(raw)<=MAX:
        raise ValueError('FILE_SIZE')
    if expected!=(512,512):
        raise ValueError('PROFILE')
    pixel_sha=hashlib.sha256();first=None;different=False;min_rgb=[255]*3;max_rgb=[0]*3
    sum_lum=sum_sq=0;n=0
    def row(y,w,h,channels,line):
        nonlocal first,different,sum_lum,sum_sq,n
        if (w,h)!=expected:raise ValueError('DIMENSIONS')
        if channels not in (3,4):raise ValueError('COLOR_PROFILE')
        # decode only an already-bounded scanline.
        rgb=bytes(line) if channels==3 else bytes(v for j,v in enumerate(line) if j%4!=3)
        pixel_sha.update(rgb)
        for i in range(0,len(rgb),3):
            r,g,b=rgb[i:i+3];color=(r,g,b)
            if first is None:first=color
            elif color!=first:different=True
            for j,c in enumerate(color):min_rgb[j]=min(min_rgb[j],c);max_rgb[j]=max(max_rgb[j],c)
            # Integer 8-bit luma; informative only, not a photography score.
            l=(77*r+150*g+29*b+128)//256;sum_lum+=l;sum_sq+=l*l;n+=1
    try:w,h,channels,_,_,alpha=scan(raw,row)
    except (ValueError,zlib.error) as e:raise ValueError('PNG_STRUCTURE_OR_PROFILE:'+str(e)) from e
    if (w,h)!=expected or n!=w*h:raise ValueError('DIMENSIONS')
    if alpha!=(0,0,w*h):raise ValueError('NON_OPAQUE')
    sigma=math.sqrt(max(0,sum_sq/n-(sum_lum/n)**2))
    return dict(schema='bob.image.output.1',structural='verified',status='candidate' if different else 'content_hold',
                reason=None if different else 'constant_pixels',width=w,height=h,channels=channels,
                byte_sha256=hashlib.sha256(raw).hexdigest(),rgb_sha256=pixel_sha.hexdigest(),
                min_rgb=min_rgb,max_rgb=max_rgb,luma_stddev=round(sigma,3),pixel_count=n,
                prompt_adherence='unverified',photorealism='unverified',authentic_photo=False)
def inspect_file(path):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError('FILE_TYPE')
    with p.open('rb') as f:raw=f.read(MAX+1)
    return inspect_raw(raw)
