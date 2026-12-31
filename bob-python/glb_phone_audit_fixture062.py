import json,struct
from glb_texture_compare_fixture061 import png
from glb_uv_fixture061 import FILES as UV_FILES
def fixture():
 data=bytearray();views=[];acc=[]
 def view(raw):
  off=len(data);data.extend(raw);data.extend(b'\0'*((-len(raw))%4));views.append({'buffer':0,'byteOffset':off,'byteLength':len(raw)});return len(views)-1
 def add(raw,count,typ,component):
  acc.append({'bufferView':view(raw),'componentType':component,'count':count,'type':typ});return len(acc)-1
 p=add(struct.pack('<12f',0,0,0,1,0,0,1,1,0,0,1,0),4,'VEC3',5126)
 u=add(struct.pack('<8f',0,0,1,0,1,1,0,1),4,'VEC2',5126)
 i=add(struct.pack('<6H',0,1,2,0,2,3),6,'SCALAR',5123)
 im=view(png(1024,1024))
 doc={'asset':{'version':'2.0'},'buffers':[{'byteLength':len(data)}],'bufferViews':views,'accessors':acc,'images':[{'bufferView':im,'mimeType':'image/png'}],'textures':[{'source':0}],'materials':[{'pbrMetallicRoughness':{'baseColorTexture':{'index':0}}}],'meshes':[{'primitives':[{'attributes':{'POSITION':p,'TEXCOORD_0':u},'indices':i,'material':0}]}],'nodes':[{'mesh':0}],'scenes':[{'nodes':[0]}],'scene':0}
 j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
 return struct.pack('<4sII',b'glTF',2,28+len(j)+len(data))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data
FILES={'model.glb':fixture(),**UV_FILES}
