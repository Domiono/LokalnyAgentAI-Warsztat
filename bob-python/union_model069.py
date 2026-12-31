"""Checked exterior union of an existing rectilinear local model."""
import base64,hashlib,io,json,math,re,struct,zipfile
from natural_chat import fold
from creative_recipe import validate_recipe
from part_edit067 import graph,EPS
from sketch_parts060 import bounds
from solid_boolean067 import build
from sketch_glb060 import texture
from sketch_renderer059 import _PERIOD
from glb_fit062 import parse
from glb_index_exact065 import pack_raw
from glb_scene060 import inspect
from local_blender059 import current,revision
from scene_goal_facts068 import verification
BAD="Nie połączyłem części w jedną bryłę. Potrzebuję bieżącego własnego modelu składającego się z 2–7 połączonych prostokątnych brył bez zaokrągleń, obrotów i przenikania, o jednym wspólnym materiale. Nie zmieniam oryginału ani nie zgaduję utraconych materiałów."
P=re.compile(r"(?:polacz|scal) (?:wszystkie )?czesci (?:obecnego |aktualnego )?modelu w jedna (?:szczelna |pelna )?bryle(?:,? usun wewnetrzne sciany)?")
def request(text):return bool(P.fullmatch(" ".join(fold(text).split()).rstrip(" .!?")))
def need(b):
 if not b:raise ValueError(BAD)
def prepare(r):
 r=validate_recipe(r);parts=r["parts"];need(r["name"] in ("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic") and 2<=len(parts)<=7 and len(r["materials"])==1 and all(p["shape"]=="box" for p in parts))
 need(r["materials"][0]["texture"] in ("solid","wood","metal","stone","fabric"));graph(r);bb=[bounds(p) for p in parts];ops=[];vol=area=0
 for b,p in zip(bb,parts):
  lo=[round(k[0]*10000) for k in b];hi=[round(k[1]*10000) for k in b]
  need(all(abs(v/10000-k[j])<EPS for v,j,k in [(lo[k],0,b[k]) for k in range(3)]+[(hi[k],1,b[k]) for k in range(3)]))
  ops.append(("add",lo,[v-u for u,v in zip(lo,hi)]));w,d,h=p["size"];vol+=w*d*h;area+=2*(w*d+w*h+d*h)
 contacts=0
 for i,a in enumerate(bb):
  for b in bb[i+1:]:
   overlap=[min(x[1],y[1])-max(x[0],y[0]) for x,y in zip(a,b)]
   if sum(abs(v)<=EPS for v in overlap)==1 and sum(v>EPS for v in overlap)==2:
    area-=2*math.prod(v for v in overlap if v>EPS);contacts+=1
 need(contacts>=1 and area>0);return r,ops,vol,area,contacts
def convert(source,modifier=None):
 r,ops,expected,area,contacts=prepare(source);source_volume,source_area=expected,area;cut=None
 if modifier is not None:ops,expected,area,cut=modifier(r,ops,expected,area)
 archive,png,report=build(ops)
 with zipfile.ZipFile(io.BytesIO(archive)) as z:raw=z.read("model.glb")
 doc,bc=parse(raw);buf=bytearray(bc[8:]);v=doc["bufferViews"][0];count=doc["accessors"][0]["count"];need(v["byteLength"]==len(buf)==count*32 and count%3==0)
 m=r["materials"][0];period=_PERIOD[m["texture"]];surface=0;volume=0
 for i in range(0,count,3):
  xyz=[]
  for j in range(3):
   off=(i+j)*32;row=struct.unpack_from("<8f",buf,off);p=row[:3];n=row[3:6];xyz.append(p);k=max(range(3),key=lambda q:abs(n[q]));a,b=(k+1)%3,(k+2)%3
   need(abs(n[k])>.999999 and all(abs(n[q])<EPS for q in range(3) if q!=k));u=p[a]/period[0];w=p[b]/period[1]*(1 if n[k]>0 else -1);struct.pack_into("<2f",buf,off+24,u,w)
  a,b,c=xyz;ab=[v-u for u,v in zip(a,b)];ac=[v-u for u,v in zip(a,c)];cross=(ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]);surface+=math.sqrt(sum(v*v for v in cross))/2
  volume+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
 need(math.isclose(surface,area,rel_tol=1e-6,abs_tol=1e-8) and math.isclose(volume,expected,rel_tol=1e-6,abs_tol=1e-8))
 pbr={"baseColorFactor":[*m["color"],1],"metallicFactor":m["metallic"],"roughnessFactor":m["roughness"]};image=None
 if m["texture"]!="solid":
  image=texture(m);offset=len(buf);buf.extend(image);doc["bufferViews"].append({"buffer":0,"byteOffset":offset,"byteLength":len(image)});doc["images"]=[{"bufferView":1,"mimeType":"image/png"}];doc["textures"]=[{"source":0}];pbr.update(baseColorFactor=[1,1,1,1],baseColorTexture={"index":0})
 doc["materials"]=[{"name":m["id"],"pbrMetallicRoughness":pbr}];doc["nodes"][0]["name"]="polaczona_bryla";doc["buffers"][0]["byteLength"]=len(buf);buf.extend(b"\0"*((-len(buf))%4));glb=pack_raw(doc,buf)
 metrics={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=metrics);need(metrics["triangles"]==report["triangles"] and metrics["dims"]==report["dimensions_m"])
 report.update(source_parts=len(r["parts"]),source_triangles=12*len(r["parts"]),source_contact_pairs=contacts,source_volume_m3=source_volume,exterior_area_m2=surface,source_expected_area_m2=source_area,material=m["id"],texture_sha256=hashlib.sha256(image).hexdigest() if image else None,uv="world_planar",preview="geometry_only",geometric_watertight=True,source_recipe_sha256=hashlib.sha256(json.dumps(r,sort_keys=True,separators=(",",":")).encode()).hexdigest())
 if cut is not None:report.update(cut=cut,expected_volume_m3=expected,expected_exterior_area_m2=area)
 out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report))
 blob=out.getvalue();verification("B",blob);return blob,png,report
def handle(chat,text,a):
 chat.add("user",text)
 try:
  draft=current(chat,a) if isinstance(a,dict) and a.get("kind")=="local_blender" else None;need(draft is not None);prior=revision(a);need(prior is not None)
  archive,png,r=convert(draft["recipe"])
  return chat.result(f"Połączyłem {r['source_parts']} części w jedną geometrycznie szczelną bryłę, bez wewnętrznych ścian styku. Objętość {r['volume_m3']:.4f} m³, zachowany wspólny materiał; UV wyliczone na nowo. To podgląd geometrii, nie render materiału. GLB ma {r['triangles']} trójkątów; to nowa kopia, nie gwarancja zmniejszenia liczby trójkątów. Oryginał bez zmian.",anchor={"kind":"local_chat_history","union_model069":{"source_revision":prior,"artifact_sha256":hashlib.sha256(archive).hexdigest(),"model_invoked":False}},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError,struct.error,zipfile.BadZipFile):return chat.result(BAD)
