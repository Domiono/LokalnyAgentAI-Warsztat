"""Small bounded Radiance RGBE equirectangular environment validator."""
import re
CAP=4*1024*1024
BAD="Nie przygotowałem oświetlenia HDRI. Wymagam lokalnej mapy Radiance RGBE (.hdr), orientacji -Y +X, proporcji 2:1, do 1024×512 px i 4 MiB, standardowych skompresowanych wierszy RLE."
def check(raw):
 if not 30<=len(raw)<=CAP:raise ValueError(BAD)
 split=raw.find(b"\n\n",0,4096)
 if split<0:raise ValueError(BAD)
 header=raw[:split].decode("ascii");lines=header.split("\n")
 if lines[0] not in ("#?RADIANCE","#?RGBE") or any(len(x)>256 or any(ord(v)<32 or ord(v)>126 for v in x) for x in lines):raise ValueError(BAD)
 fmt=0
 for line in lines[1:]:
  if line=="FORMAT=32-bit_rle_rgbe":fmt+=1
  elif line.startswith("#") or line.startswith("SOFTWARE="):continue
  # Only known harmless metadata; reject extra formats, exposure changes,
  # external references and unhandled orientation.
  else:raise ValueError(BAD)
 if fmt!=1:raise ValueError(BAD)
 end=raw.find(b"\n",split+2,split+100)
 if end<0:raise ValueError(BAD)
 m=re.fullmatch(rb"-Y ([0-9]{1,4}) \+X ([0-9]{1,4})",raw[split+2:end])
 if not m:raise ValueError(BAD)
 h,w=map(int,m.groups())
 if not 4<=h<=512 or w!=h*2 or w<8:raise ValueError(BAD)
 pos=end+1;lit=False
 for _ in range(h):
  if raw[pos:pos+4]!=bytes((2,2,w>>8,w&255)):raise ValueError(BAD)
  pos+=4
  for c in range(4):
   used=0
   while used<w:
    if pos>=len(raw):raise ValueError(BAD)
    count=raw[pos];pos+=1
    if count==0:raise ValueError(BAD)
    if count>128:
     count-=128
     if pos>=len(raw):raise ValueError(BAD)
     v=raw[pos];pos+=1;vals=(v,)
    else:
     if pos+count>len(raw):raise ValueError(BAD)
     vals=raw[pos:pos+count];pos+=count
    used+=count
    if used>w or c==3 and max(vals)>150:raise ValueError(BAD)
    if c<3 and any(vals):lit=True
 if pos!=len(raw) or not lit:raise ValueError(BAD)
 return [w,h]
