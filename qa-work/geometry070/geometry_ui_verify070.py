"""Independent exact GLB verifier for two actual synthetic UI exports."""
import hashlib,json,math,struct
from collections import Counter,defaultdict
from pathlib import Path
from geometry_ui_cases070 import CASES
GOLDEN=json.loads(Path(__file__).with_name('geometry-ui-golden070.json').read_text())
def verify(raw,name,platform):
    g=GOLDEN[name];f=CASES[name];p=g['proof']
    sha=hashlib.sha256(raw).hexdigest()
    assert sha==g[platform+'_glb_sha256'],sha
    assert len(raw)<2*1024*1024 and struct.unpack_from('<4sII',raw)==(b'glTF',2,len(raw))
    jn,jt=struct.unpack_from('<I4s',raw,12);assert jt==b'JSON'
    j=json.loads(raw[20:20+jn]);bn,bt=struct.unpack_from('<I4s',raw,20+jn);assert bt==b'BIN\0' and 28+jn+bn==len(raw)
    b=raw[28+jn:];pa,ia=j['accessors'];pv,iv=j['bufferViews']
    assert pa['componentType']==5126 and pa['type']=='VEC3' and ia['componentType']==5125 and ia['type']=='SCALAR'
    assert j['meshes'][0]['primitives']==[{'attributes':{'POSITION':0},'indices':1,'material':0}]
    v0=struct.unpack_from('<'+'f'*3*pa['count'],b,pv['byteOffset']);tri=struct.unpack_from('<'+'I'*ia['count'],b,iv['byteOffset'])
    # glTF Y-up -> typed Z-up.
    v=[(a,-c,b) for a,b,c in zip(v0[::3],v0[1::3],v0[2::3])]
    faces=list(zip(tri[::3],tri[1::3],tri[2::3]));edges=Counter();adj=defaultdict(set);vol=0
    assert len(v)==p['vertices'] and len(faces)==p['triangles']
    for a,b,c in faces:
        assert len({a,b,c})==3 and 0<=min(a,b,c)<=max(a,b,c)<len(v)
        A,B,C=(v[i] for i in (a,b,c));ab=[B[i]-A[i] for i in range(3)];ac=[C[i]-A[i] for i in range(3)]
        n=[ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]]
        assert sum(x*x for x in n)>1e-20
        vol+=sum(A[i]*n[i] for i in range(3))/6
        for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1;adj[x].add(y);adj[y].add(x)
    assert all(n==1 and edges[y,x]==1 for (x,y),n in edges.items())
    seen={0};stack=[0]
    while stack:
        for x in adj[stack.pop()]-seen:seen.add(x);stack.append(x)
    assert len(seen)==len(v)
    genus=1-(len(v)-len(edges)//2+len(faces))//2
    assert genus==f['holes']==p['genus'] and math.isclose(vol,p['volume'],rel_tol=1e-6)
    for i in range(3):
        assert abs(min(q[i] for q in v)-f['min_cm'][i]/100)<.001
        assert abs(max(q[i] for q in v)-f['max_cm'][i]/100)<.001
    mat=j['materials'][0]['pbrMetallicRoughness'];assert mat=={'baseColorFactor':[.37,.52,.63,1],'metallicFactor':.12,'roughnessFactor':.70}
    # Independent vertical ray via XY barycentric interpolation.
    for ray in f['checks']:
        x,y,z=[q/100 for q in ray['origin_cm']];hits=[]
        for a,b,c in faces:
            A,B,C=(v[i] for i in (a,b,c));d=(B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1])
            if abs(d)<1e-15:continue
            u=((B[1]-C[1])*(x-C[0])+(C[0]-B[0])*(y-C[1]))/d
            w=((C[1]-A[1])*(x-C[0])+(A[0]-C[0])*(y-C[1]))/d
            if min(u,w,1-u-w)>=-1e-8:
                h=u*A[2]+w*B[2]+(1-u-w)*C[2]
                if z>=h:hits.append(z-h)
        assert (not hits if ray['clear'] else hits and abs(min(hits)-ray['distance_cm']/100)<.001)
    return dict(case=name,platform=platform,sha256=sha,vertices=len(v),triangles=len(faces),genus=genus,volume=vol)
if __name__=='__main__':
    import sys
    print(json.dumps(verify(Path(sys.argv[1]).read_bytes(),sys.argv[2],sys.argv[3]),sort_keys=True))
