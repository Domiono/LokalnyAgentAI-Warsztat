import json,struct
def fixture():
 values=struct.pack('<15f',0,.5,1.25,0,1,.5,0,0,0,1,0,0,2,0,0)
 doc={'asset':{'version':'2.0'},'buffers':[{'byteLength':len(values)}],'bufferViews':[{'buffer':0,'byteOffset':0,'byteLength':12},{'buffer':0,'byteOffset':12,'byteLength':12},{'buffer':0,'byteOffset':24,'byteLength':36}],'accessors':[{'bufferView':0,'componentType':5126,'count':3,'type':'SCALAR','min':[0],'max':[99]},{'bufferView':1,'componentType':5126,'count':3,'type':'SCALAR'},{'bufferView':2,'componentType':5126,'count':3,'type':'VEC3'}],'nodes':[{'name':'Root'}],'animations':[{'name':'Walk QA','samplers':[{'input':0,'output':2}],'channels':[{'sampler':0,'target':{'node':0,'path':'translation'}}]},{'name':'Broken QA','samplers':[{'input':1,'output':2}],'channels':[{'sampler':0,'target':{'node':0,'path':'translation'}}]}]}
 data=json.dumps(doc,separators=(',',':')).encode();data+=b' ' *((-len(data))%4)
 return struct.pack('<4sII',b'glTF',2,12+8+len(data)+8+len(values))+struct.pack('<I4s',len(data),b'JSON')+data+struct.pack('<I4s',len(values),b'BIN\0')+values
FILES={'anim.glb':fixture(),'bad.glb':b'invalid'}
