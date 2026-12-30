import json,struct
def fixture():
 data=struct.pack('<12f',-1,0,2,999,1,3,6,999,float('nan'),0,0,999)
 doc={'asset':{'version':'2.0'},'buffers':[{'byteLength':len(data)}],'bufferViews':[{'buffer':0,'byteOffset':0,'byteLength':32,'byteStride':16},{'buffer':0,'byteOffset':32,'byteLength':16,'byteStride':16}],'accessors':[{'bufferView':0,'componentType':5126,'count':2,'type':'VEC3','min':[0,0,0],'max':[99,99,99]},{'bufferView':1,'componentType':5126,'count':1,'type':'VEC3','min':[0,0,0],'max':[0,0,0]}],'meshes':[{'primitives':[{'attributes':{'POSITION':0}},{'attributes':{'POSITION':1}}]}]}
 text=json.dumps(doc,separators=(',',':')).encode();text+=b' '*((-len(text))%4)
 return struct.pack('<4sII',b'glTF',2,12+8+len(text)+8+len(data))+struct.pack('<I4s',len(text),b'JSON')+text+struct.pack('<I4s',len(data),b'BIN\0')+data
FILES={'bounds.glb':fixture(),'bad.glb':b'invalid'}
