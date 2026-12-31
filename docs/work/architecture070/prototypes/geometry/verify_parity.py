import pathlib,struct,json,subprocess
P=pathlib.Path(__file__).parent
def read_glb(p):
    data=p.read_bytes();magic,version,n=struct.unpack_from('<4sII',data);assert magic==b'glTF' and version==2 and n==len(data)
    nj,k=struct.unpack_from('<I4s',data,12);assert k==b'JSON'
    j=json.loads(data[20:20+nj]);nb,k=struct.unpack_from('<I4s',data,20+nj);assert k==b'BIN\0' and nb==len(data)-28-nj
    b=data[28+nj:];v=j['bufferViews'];p=struct.unpack('<%df'%(v[0]['byteLength']//4),b[:v[0]['byteLength']]);i=struct.unpack('<%dI'%(v[1]['byteLength']//4),b[v[1]['byteOffset']:])
    return (p,i,j['materials'])
for name,color in [('open-spherical-bowl',['.73','.54','.32']),('flanged-ring',['.24','.42','.58']),('rounded-cap',['.32','.62','.34'])]:
    assert read_glb(P/'output'/f'{name}.glb')==read_glb(P/'java-output'/f'{name}.glb')
    print('PARITY PASS',name)
    source=P/'output'/f'{name}.json';receipt=P/'java-output'/f'{name}.bin';b=bytearray(receipt.read_bytes())
    # independent wrong source digest / degenerate triangle and incorrect material
    tampered=[bytes(b[:8])+bytes(32)+bytes(b[40:]),bytes(b[:-4])+bytes(b[-8:-4])]
    for k,data in enumerate(tampered):
        path=P/'java-output'/f'{name}-tamper{k}.bin';path.write_bytes(data);dst=path.with_suffix('.glb')
        mandatory=['java','-cp',str(P/'java-classes'),'GeometryHost070',str(source),str(path),str(dst),*color,'.2','.65']
        proc=subprocess.run(mandatory,capture_output=True,timeout=10);assert proc.returncode!=0 and not dst.exists()
    dst=P/'java-output'/f'{name}-wrong-material.glb';cmd=['java','-cp',str(P/'java-classes'),'GeometryHost070',str(source),str(receipt),str(dst),'0','0','0','.2','.65']
    proc=subprocess.run(cmd,capture_output=True,timeout=10);assert proc.returncode!=0 and not dst.exists()
    print('HELD source/triangle/material tamper',name)
