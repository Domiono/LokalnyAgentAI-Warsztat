import json,struct
def fixture():
 data=struct.pack('<9f6H',0,0,0,1,0,0,0,1,0,0,1,2,0,3,1)
 doc={'asset':{'version':'2.0'},'buffers':[{'byteLength':len(data)}],'bufferViews':[{'buffer':0,'byteOffset':0,'byteLength':36},{'buffer':0,'byteOffset':36,'byteLength':6},{'buffer':0,'byteOffset':42,'byteLength':6}],'accessors':[{'bufferView':0,'componentType':5126,'count':3,'type':'VEC3'},{'bufferView':1,'componentType':5123,'count':3,'type':'SCALAR'},{'bufferView':2,'componentType':5123,'count':3,'type':'SCALAR'}],'meshes':[{'primitives':[{'attributes':{'POSITION':0},'indices':1},{'attributes':{'POSITION':0},'indices':2},{'attributes':{'POSITION':0},'mode':1}]}]}
 text=json.dumps(doc,separators=(',',':')).encode();text+=b' '*((-len(text))%4)
 return struct.pack('<4sII',b'glTF',2,12+8+len(text)+8+len(data))+struct.pack('<I4s',len(text),b'JSON')+text+struct.pack('<I4s',len(data),b'BIN\0')+data
FILES={'indices.glb':fixture(),'bad.glb':b'invalid'}
