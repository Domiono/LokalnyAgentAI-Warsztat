import json,struct
from atlas_fixture058 import FILES as PNG_FILES
from jpeg_fixture056 import JPEG
def fixture():
 p=PNG_FILES['a.png'];pad=b'\0'*((-len(p))%4);offset=len(p)+len(pad);binary=p+pad+JPEG;rawlen=len(binary);binary+=b'\0'*((-rawlen)%4)
 doc={'asset':{'version':'2.0'},'buffers':[{'byteLength':rawlen}],'bufferViews':[{'buffer':0,'byteLength':len(p)},{'buffer':0,'byteOffset':offset,'byteLength':len(JPEG)}],'images':[{'name':'PNG QA','bufferView':0,'mimeType':'image/png'},{'name':'JPEG QA','bufferView':1,'mimeType':'image/jpeg'},{'name':'duplicate','bufferView':0,'mimeType':'image/png'},{'uri':'https://example.invalid/never-fetch.png'}],'textures':[{'source':0},{'source':1},{'source':2},{'source':3}]}
 data=json.dumps(doc,separators=(',',':')).encode();data+=b' ' *((-len(data))%4)
 return struct.pack('<4sII',b'glTF',2,12+8+len(data)+8+len(binary))+struct.pack('<I4s',len(data),b'JSON')+data+struct.pack('<I4s',len(binary),b'BIN\0')+binary
FILES={'textures.glb':fixture(),'bad.glb':b'invalid'}
