from atlas_fixture058 import png
def gray(values,w,h):return png(w,h,b'',ch=3,raw=bytes(v for x in values for v in (x,x,x)))
FILES={'height.png':gray([0,128,255,0,128,255,0,128,255],3,3),'tile.png':gray([0,128,255,0,64,200,30,64,255,20,50,255,0,128,255,0],4,4),'existing.png':gray([50]*4,2,2),'color.png':png(2,2,b'\xff\x00\x00',3)}
