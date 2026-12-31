"""Independent numeric GLB payload comparison for actual Python/JVM CSG exports."""
import pathlib,struct,json
P=pathlib.Path(__file__).parent
def read(p):
 raw=p.read_bytes();magic,version,n=struct.unpack_from('<4sII',raw);assert (magic,version,n)==(b'glTF',2,len(raw))
 nj,k=struct.unpack_from('<I4s',raw,12);assert k==b'JSON'
 j=json.loads(raw[20:20+nj]);nb,k=struct.unpack_from('<I4s',raw,20+nj);assert k==b'BIN\0' and nb==len(raw)-28-nj
 b=raw[28+nj:];v=j['bufferViews'];positions=struct.unpack('<%df'%(v[0]['byteLength']//4),b[:v[0]['byteLength']]);indices=struct.unpack('<%dI'%(v[1]['byteLength']//4),b[v[1]['byteOffset']:])
 return positions,indices,j['materials']
assert read(P/'new-shape.glb')==read(P/'new-shape-jvm.glb')
print('ACTUAL GLB POSITION/INDEX/MATERIAL NUMERIC PARITY PASS (not same serialized bytes)')
