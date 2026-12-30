import json,struct
def fixture():
 doc={'asset':{'version':'2.0'},'nodes':[{'name':'Normal'},{'name':'Mirror','scale':[-1,1,1]},{'name':'Squashed','scale':[1,0,2]},{'name':'Rotated','rotation':[0,0,0,2]},{'name':'Sheared','matrix':[1,0,0,0,0.5,1,0,0,0,0,1,0,0,0,0,1]},{'name':'Mixed','matrix':[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],'scale':[1,1,1]}]}
 data=json.dumps(doc,separators=(',',':')).encode();data+=b' ' *((-len(data))%4);return struct.pack('<4sII',b'glTF',2,20+len(data))+struct.pack('<I4s',len(data),b'JSON')+data
FILES={'rig.glb':fixture(),'bad.glb':b'invalid'}
