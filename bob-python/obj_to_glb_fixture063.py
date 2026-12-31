import io,json,struct,zipfile,math
FILES={"Model.obj":b"mtllib NOT_READ.mtl\nv 0 0 0\nv 2 0 0\nv 2 1 0\nv 0 1 0\nvt 0 0\nvt 1 0\nvt 1 1\nvt 0 1\nusemtl ignored\nf -4/-4 -3/-3 -2/-2 -1/-1\n","Bad.obj":b"v 0 0 0\nv 2 0 0\nv 0 1 0\nv 2 1 0\nf 1 2 3 4\n"}
Q="Przekonwertuj OBJ Model.obj na GLB bez materialow"
BAD="Przekonwertuj OBJ Bad.obj na GLB bez materialow"
def verify(raw):
 from glb_scene060 import inspect
 from png_alpha056 import decode
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"}
  g=z.read("model.glb");r=json.loads(z.read("report.json"));p=z.read("preview.png")
 assert r["triangles"]==2 and r["materials_omitted"] and r["uv_preserved_v_flipped"] and r["flat_normals_recomputed"]
 m={};tri=[];inspect(lambda i,n:g[i:i+n],len(g),triangles=tri,metrics=m)
 assert m["triangles"]==2 and m["dims"]==[2,1,0]
 n=struct.unpack_from("<I",g,12)[0];doc=json.loads(g[20:20+n]);bin=g[28+n:];assert len(bin)==6*32
 assert doc["meshes"][0]["primitives"][0]["attributes"]=={"POSITION":0,"NORMAL":1,"TEXCOORD_0":2}
 assert "images" not in doc and "textures" not in doc
 records=list(struct.iter_unpack("<8f",bin));expected={(0,0,0):(0,1),(2,0,0):(1,1),(2,1,0):(1,0),(0,1,0):(0,0)}
 assert set(tuple(row[:3]) for row in records)==set(expected)
 for row in records:assert tuple(row[3:6])==(0,0,1) and tuple(row[6:])==expected[tuple(row[:3])]
 assert decode(p)[:2]==(256,256)
 return m["dims"]
