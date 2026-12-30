import json,struct
def fixture():
 data=struct.pack('<6f8B8f8B',0,0,0,1,1,1,*([0]*8),.25,.25,.25,.25,0,0,0,0,128,127,0,0,255,0,0,0)
 doc={'asset':{'version':'2.0'},'buffers':[{'byteLength':len(data)}],'bufferViews':[{'buffer':0,'byteOffset':0,'byteLength':24},{'buffer':0,'byteOffset':24,'byteLength':8},{'buffer':0,'byteOffset':32,'byteLength':32},{'buffer':0,'byteOffset':64,'byteLength':8}],'accessors':[{'bufferView':0,'componentType':5126,'count':2,'type':'VEC3'},{'bufferView':1,'componentType':5121,'count':2,'type':'VEC4'},{'bufferView':2,'componentType':5126,'count':2,'type':'VEC4'},{'bufferView':3,'componentType':5121,'normalized':True,'count':2,'type':'VEC4'}],'meshes':[{'primitives':[{'attributes':{'POSITION':0,'JOINTS_0':1,'WEIGHTS_0':2}},{'attributes':{'POSITION':0,'JOINTS_0':1,'WEIGHTS_0':3}},{'attributes':{'POSITION':0,'JOINTS_0':1,'WEIGHTS_0':2,'WEIGHTS_1':3}},{'attributes':{'POSITION':0}}]}]}
 text=json.dumps(doc,separators=(',',':')).encode();text+=b' '*((-len(text))%4)
 return struct.pack('<4sII',b'glTF',2,12+8+len(text)+8+len(data))+struct.pack('<I4s',len(text),b'JSON')+text+struct.pack('<I4s',len(data),b'BIN\0')+data
FILES={'weights.glb':fixture(),'bad.glb':b'broken'}
