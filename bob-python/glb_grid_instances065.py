"""Populate a static GLB scene with a grounded grid of shared-mesh instances."""
import base64,copy,io,json,math,re,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from glb_scene060 import inspect
from glb_bounds059 import integer
from glb_preview060 import raster
from program_adapters import safe_path
BAD="Nie przygotowałem siatki instancji. Wymagam statycznego samodzielnego GLB 2.0 do 6 MiB, 2–64 kopii, rozstawu centrów X×Z większego od obrysu modelu i łącznie do 20 tys. trójkątów. Oryginał bez zmian."
def request(t):
 m=re.fullmatch(r"(?iu)(?:rozstaw|powiel|ułóż|uloz)\s+model\s+GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+w\s+siatce\s+([1-9][0-9]?)\s*[x×]\s*([1-9][0-9]?)\s+odst[ęe]p\s+([1-9][0-9]{0,4})\s*[x×]\s*([1-9][0-9]{0,4})\s*cm[?!]?",t.strip())
 return (m[1],*(int(m[i]) for i in range(2,6))) if m else None
def unique(pairs):
 out={}
 for k,v in pairs:
  if k in out:raise ValueError(BAD)
  out[k]=v
 return out
def grid(raw,cols,rows,dx,dz):
 if not 2<=cols*rows<=64 or not 1<=cols<=64 or not 1<=rows<=64 or not 1<=dx<=10000 or not 1<=dz<=10000:raise ValueError(BAD)
 doc,bc=parse(raw);n=struct.unpack_from("<I",raw,12)[0]
 if n>80000:raise ValueError(BAD)
 json.loads(raw[20:20+n].decode("utf8"),object_pairs_hook=unique)
 old=copy.deepcopy(doc);before={};source_tris=[]
 inspect(lambda i,n:raw[i:i+n],len(raw),triangles=source_tris,metrics=before)
 if len(source_tris)*cols*rows>20000 or any(abs(v)>10000 for v in before["lo"]+before["hi"]):raise ValueError(BAD)
 sx,sz=dx/100,dz/100
 w,h,d=before["dims"]
 if (cols>1 and sx<w-1e-8) or (rows>1 and sz<d-1e-8):raise ValueError(BAD)
 # Traverse only scene roots; glb_scene.inspect has checked the reachable tree.
 original_nodes=old["nodes"];roots=old["scenes"][0]["nodes"]
 visited=set();reachable=[];stack=list(reversed(roots))
 while stack:
  i=integer(stack.pop())
  if i in visited:raise ValueError(BAD)
  visited.add(i);reachable.append(i);stack.extend(reversed(original_nodes[i].get("children",[])))
 if len(original_nodes)+(cols*rows-1)*len(reachable)+cols*rows>1000:raise ValueError(BAD)
 nodes=doc["nodes"];scene_roots=[];translations=[]
 cx=(before["lo"][0]+before["hi"][0])/2;cz=(before["lo"][2]+before["hi"][2])/2
 for iz in range(rows):
  for ix in range(cols):
   number=len(translations);t=[(ix-(cols-1)/2)*sx-cx,-before["lo"][1],(iz-(rows-1)/2)*sz-cz]
   translations.append(t)
   if number==0:childroots=roots[:]
   else:
    mapping={i:len(nodes)+j for j,i in enumerate(reachable)}
    for i in reachable:
     node=copy.deepcopy(original_nodes[i])
     if "children" in node:node["children"]=[mapping[j] for j in node["children"]]
     if isinstance(node.get("name"),str):node["name"]=node["name"][:80]+"_grid"+str(number+1)
     nodes.append(node)
    childroots=[mapping[j] for j in roots]
   scene_roots.append(len(nodes));nodes.append({"name":f"Bob grid {ix+1} {iz+1}","translation":t,"children":childroots})
 doc["scenes"][0]["nodes"]=scene_roots
 js=json.dumps(doc,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4);total=20+len(js)+len(bc)
 if total>CAP:raise ValueError(BAD)
 out=struct.pack("<4sIII4s",b"glTF",2,total,len(js),b"JSON")+js+bc
 verified,vbc=parse(out)
 if vbc!=bc or any(verified.get(k)!=old.get(k) for k in ("accessors","bufferViews","buffers","meshes","materials","textures","images")):raise ValueError(BAD)
 after={};tris=[];inspect(lambda i,n:out[i:i+n],len(out),triangles=tris,metrics=after)
 if len(tris)!=len(source_tris)*cols*rows or not all(math.isclose(a,b,abs_tol=1e-7,rel_tol=1e-9) for a,b in zip(after["dims"],(w+sx*(cols-1),h,d+sz*(rows-1)))) or abs(after["lo"][1])>1e-7:raise ValueError(BAD)
 # The source primitive order, complete triangle corners and X/Z translations are tested.
 for k,t in enumerate(translations):
  for src,placed in zip(source_tris,tris[k*len(source_tris):(k+1)*len(source_tris)]):
   if any(not math.isclose(a+b,c,abs_tol=1e-7,rel_tol=1e-9) for sp,pp in zip(src,placed) for a,b,c in zip(sp,t,pp)):raise ValueError(BAD)
 image=raster(tris,"iso");report={"copies":cols*rows,"cols":cols,"rows":rows,"spacing_m":[sx,sz],"dimensions_m":after["dims"],"triangles_source":len(source_tris),"triangles_grid":len(tris),"mesh_count":len(doc["meshes"]),"bin_bytes":len(bc)-8,"bin_unchanged":True,"translations":translations,"notes":"Shared mesh/material/image references, duplicated nodes only; no GPU instancing or draw-call claim"}
 return out,image,report
def answer(r):
 return f"Rozstawiłem {r['copies']} kopii modelu w siatce {r['cols']} × {r['rows']}, centra X/Z co {r['spacing_m'][0]:g} / {r['spacing_m'][1]:g} m. Łącznie {r['triangles_grid']} trójkątów widocznej geometrii; dane siatek i tekstur w BIN są wspólne i identyczne z oryginałem. Siatka wycentrowana, minimum Y=0. Podgląd bez tekstur; nie mierzyłem draw call ani FPS. Oryginał bez zmian."
def handle(chat,cmd):
 try:
  path,*args=cmd;p=safe_path(chat.s.w.root,path,{".glb"})
  with p.open("rb") as f:raw=f.read(CAP+1)
  out,image,r=grid(raw,*args);b=io.BytesIO()
  with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
   z.writestr("model.glb",out);z.writestr("preview.png",image);z.writestr("report.json",json.dumps(r,allow_nan=False))
  return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(image).decode(),model_archive=base64.b64encode(b.getvalue()).decode())
 except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError):return chat.result(BAD)
