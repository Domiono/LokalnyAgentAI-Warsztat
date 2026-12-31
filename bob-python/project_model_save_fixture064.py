from glb_tube_fixture064 import Q,verify
import zipfile,io
SAVE="Zapisz ten model w projekcie jako Wlasny.glb"
SECOND="Zbuduj rure po trasie: 0/0; 120/0; 120/80 cm promien 5 cm scianka 1 cm"
def check(archive,raw):
 verify(archive)
 with zipfile.ZipFile(io.BytesIO(archive)) as z:assert z.read("model.glb")==raw
