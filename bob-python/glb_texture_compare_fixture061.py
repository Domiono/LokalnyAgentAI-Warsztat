import json,struct,zlib
def png(w,h):
    def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+bytes([20,40,60,255])*w)*h))+chunk(b'IEND',b'')
def fixture(size,external=False):
    data=b'';views=[];images=[]
    for w in (size,64):
        p=png(w,w);views.append({'buffer':0,'byteOffset':len(data),'byteLength':len(p)});images.append({'bufferView':len(views)-1,'mimeType':'image/png'});data+=p+b'\0'*((-len(p))%4)
    images.append(dict(images[-1]))
    if external:images.append({'uri':'https://example.invalid/never-fetch.png'})
    doc={'asset':{'version':'2.0'},'buffers':[{'byteLength':len(data)}],'bufferViews':views,'images':images,'textures':[{'source':i} for i in range(len(images))]}
    j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
    return struct.pack('<4sII',b'glTF',2,28+len(j)+len(data))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data
FILES={'przed.glb':fixture(256),'po.glb':fixture(128),'zewnetrzny.glb':fixture(256,True)}
