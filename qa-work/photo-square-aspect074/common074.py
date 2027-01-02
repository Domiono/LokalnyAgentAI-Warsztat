"""Shared independent strict PNG/pixel proof for small synthetic material fixtures."""
import base64,hashlib,json,math,sys
from pathlib import Path
Q=Path(__file__).resolve().parent
sys.path.insert(0,str(Q.parents[1]/'bob-python'))
from png_alpha056 import decode
NAMES=('basecolor.png','normal.png','roughness.png','height.png','report.json')
CASES=json.loads((Q/'locked-synthetic.json').read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
def make(case,target):
 b=base64.b64decode(case['source_png_base64'],validate=True);assert len(b)==case['source_bytes'] and sha(b)==case['source_sha256']
 p=Path(target);p.write_bytes(b);return b
def verify(case,maps,platform):
 assert set(maps)==set(NAMES) and platform in ('android','windows')
 r=json.loads(maps['report.json']);assert r['source_sha256']==case['source_sha256'] and r['source_dimensions']==case['source_dimensions'] and r['resolution']==256 and r['aligned_crop']==case['expected_crop'] and r['maps']==list(NAMES[:-1])
 c=r['aligned_crop'];assert c[2]-c[0]==c[3]-c[1]
 if case['source_crop_pixels'] is not None:
  assert r['crop_mode']=='center_square_no_stretch' and r['source_crop_pixels']==case['source_crop_pixels'] and 'reszta pominięta' in r['note']
 else:assert 'crop_mode' not in r and 'source_crop_pixels' not in r
 result={}
 for n in NAMES[:-1]:
  w,h,ch,pix,_,counts=decode(maps[n]);assert (w,h,ch)==(256,256,3 if n in NAMES[:2] else 1)
  assert sha(pix)==case['expected_pixel_sha256'][n][platform],(case['name'],n,sha(pix))
  assert counts==(0,0,w*h);stride=w*ch
  assert pix[:stride]==pix[-stride:] and all(pix[y*stride:y*stride+ch]==pix[(y+1)*stride-ch:(y+1)*stride] for y in range(h))
  row={'png_sha256':sha(maps[n]),'pixel_sha256':sha(pix),'bytes':len(maps[n])}
  if n=='basecolor.png':
   points=[(i%w,i//w)for i in range(w*h)if pix[i*3]>165 and pix[i*3+1]<90];assert points
   mark=[max(x for x,y in points)-min(x for x,y in points)+1,max(y for x,y in points)-min(y for x,y in points)+1]
   assert mark==case['mark'] and abs((mark[0]/mark[1])/case['target_aspect']-1)<.06;row['mark']=mark
  if n=='normal.png':
   err=max(abs(math.sqrt(sum(((pix[i+k]/255)*2-1)**2 for k in range(3)))-1)for i in range(0,len(pix),3));assert err<.009 and all(pix[i+2]>=128 for i in range(0,len(pix),3));row['max_length_error']=err
  result[n]=row
 return {'case':case['name'],'source_sha256':case['source_sha256'],'crop':c,'source_crop_pixels':r.get('source_crop_pixels'),'maps':result,'report_sha256':sha(maps['report.json'])}
