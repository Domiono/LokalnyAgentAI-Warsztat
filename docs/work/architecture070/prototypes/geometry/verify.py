"""Host proof: typed CSG receipt -> independent indexed manifold and GLB."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib,json,math,struct,sys
def sha(x):return hashlib.sha256(x).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def verify(source,receipt):
    r=json.loads(receipt);spec=json.loads(source)
    need(r['source_sha256']==sha(source) and r['wasm_sha256']=='9d749c9e04e6c2af502f2748b4f2fc667e10ecb10ed04ecd63148d8a8f001695','provenance')
    need(r['material']==spec['material'],'material mismatch')
    p=r['vertices'];t=r['triangles']
    need(9<=len(p)<=60000 and len(p)%3==0 and 3<=len(t)<=60000 and len(t)%3==0,'size')
    need(all(type(x) in (float,int) and math.isfinite(x) and abs(x)<=15 for x in p),'vertices')
    v=list(zip(p[::3],p[1::3],p[2::3]));f=list(zip(t[::3],t[1::3],t[2::3]))
    e=Counter();adj=defaultdict(set);fans=defaultdict(lambda:defaultdict(set));volume=0.0
    for a,b,c in f:
        need(all(type(i)==int and 0<=i<len(v) for i in (a,b,c)) and len({a,b,c})==3,'indices')
        A,B,C=(v[i] for i in (a,b,c)); ab=[B[i]-A[i] for i in range(3)];ac=[C[i]-A[i] for i in range(3)]
        n=[ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]]
        need(sum(x*x for x in n)>1e-20,'degenerate')
        volume+=sum(A[i]*n[i] for i in range(3))/6
        for i,j in ((a,b),(b,c),(c,a)):e[i,j]+=1;adj[i].add(j);adj[j].add(i)
        for i,j,k in ((a,b,c),(b,c,a),(c,a,b)):fans[i][j].add(k);fans[i][k].add(j)
    need(len(adj)==len(v) and all(n==1 and e[j,i]==1 for (i,j),n in e.items()),'oriented manifold edges')
    def reach(g,x):
        seen={x};stack=[x]
        while stack:
            for n in g[stack.pop()]-seen:seen.add(n);stack.append(n)
        return seen
    need(len(reach(adj,0))==len(v),'disconnected mesh')
    for fan in fans.values():need(all(len(s)==2 for s in fan.values()) and len(reach(fan,next(iter(fan))))==len(fan),'nonmanifold vertex')
    need(volume>1e-10 and abs(volume-r['reported_volume'])<=max(1e-9,volume*1e-5),'signed volume mismatch')
    bounds=[[min(q[i] for q in v) for i in range(3)],[max(q[i] for q in v) for i in range(3)]]
    return v,f,{'vertices':len(v),'triangles':len(f),'genus':1-(len(v)-len(e)//2+len(f))//2,'volume':volume,'bounds':bounds,'source_sha256':sha(source),'receipt_sha256':sha(receipt)}
def glb(v,f,s):
    # Source Z-up -> glTF Y-up, positive orientation maintained.
    v=[(a,c,-b) for a,b,c in v]
    pb=struct.pack('<%df'%(3*len(v)),*(q for p in v for q in p));ib=struct.pack('<%dI'%(3*len(f)),*(i for tri in f for i in tri));data=pb+ib
    bb=[[min(q[i] for q in v) for i in range(3)],[max(q[i] for q in v) for i in range(3)]]
    mat=s['material']
    j={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0}],'meshes':[{'primitives':[{'attributes':{'POSITION':0},'indices':1,'material':0}]}],'materials':[{'pbrMetallicRoughness':{'baseColorFactor':mat['baseColor']+[1],'metallicFactor':mat['metallic'],'roughnessFactor':mat['roughness']}}],'buffers':[{'byteLength':len(data)}],'bufferViews':[{'buffer':0,'byteOffset':0,'byteLength':len(pb),'target':34962},{'buffer':0,'byteOffset':len(pb),'byteLength':len(ib),'target':34963}],'accessors':[{'bufferView':0,'componentType':5126,'count':len(v),'type':'VEC3','min':bb[0],'max':bb[1]},{'bufferView':1,'componentType':5125,'count':3*len(f),'type':'SCALAR'}]}
    jb=json.dumps(j,separators=(',',':')).encode();jb+=b' '*(-len(jb)%4);data+=bytes(-len(data)%4)
    return struct.pack('<4sII',b'glTF',2,28+len(jb)+len(data))+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(data),b'BIN\0')+data
if __name__=='__main__':
    source=Path(sys.argv[1]).read_bytes();receipt=Path(sys.argv[2]).read_bytes();v,f,m=verify(source,receipt);data=glb(v,f,json.loads(source));Path(sys.argv[3]).write_bytes(data);m['glb_sha256']=sha(data);print(json.dumps(m))
