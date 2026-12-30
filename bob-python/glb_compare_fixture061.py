"""Two exact synthetic static GLBs: duplicate instance removed, same world extent."""
import copy
from glb_scene_fixture060 import DOC,fixture,FILES as BASE
before=copy.deepcopy(DOC);before["nodes"].append(copy.deepcopy(before["nodes"][2]));before["nodes"][0]["children"].append(4)
FILES={"przed.glb":fixture(before),"po.glb":fixture(),"skinned.glb":BASE["skinned.glb"]}
