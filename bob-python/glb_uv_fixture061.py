import json,struct,math
def fixture():
 data=bytearray();views=[];acc=[]
 def add(raw,count,typ,component,normalized=False):
  off=len(data);data.extend(raw);data.extend(b'\0'*((-len(raw))%4));views.append({'buffer':0,'byteOffset':off,'byteLength':len(raw)})
  a={'bufferView':len(views)-1,'componentType':component,'count':count,'type':typ}
  if normalized:a['normalized']=True
  acc.append(a);return len(acc)-1
 def pos(n):return add(b''.join(struct.pack('<3f',float(i%3),float(i//3),0) for i in range(n)),n,'VEC3',5126)
 pa=pos(9);u=[(0,0),(1,0),(0,1),(0,0),(1,1),(2,2),(0,0),(float('nan'),0),(0,1)];ua=add(b''.join(struct.pack('<2f',*p) for p in u),9,'VEC2',5126);ix=add(struct.pack('<9H',*range(9)),9,'SCALAR',5123)
 pb=pos(3);ub=add(struct.pack('<6H',0,0,65535,0,0,65535),3,'VEC2',5123,True);bad=add(struct.pack('<3H',0,1,99),3,'SCALAR',5123)
 doc={'asset':{'version':'2.0'},'buffers':[{'byteLength':len(data)}],'bufferViews':views,'accessors':acc,'meshes':[{'primitives':[{'attributes':{'POSITION':pa,'TEXCOORD_0':ua},'indices':ix},{'attributes':{'POSITION':pb,'TEXCOORD_0':ub}},{'attributes':{'POSITION':pb}},{'attributes':{'POSITION':pb,'TEXCOORD_0':ub},'indices':bad}]}],'nodes':[{'mesh':0}],'scenes':[{'nodes':[0]}],'scene':0}
 j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
 return struct.pack('<4sII',b'glTF',2,28+len(j)+len(data))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data
FILES={'uv.glb':fixture(),'broken.glb':b'broken'}
