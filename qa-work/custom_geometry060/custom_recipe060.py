"""Experimental, bounded primitive-based concept geometry.

No arbitrary scripts, no external file paths, no interpretation of fields as
commands. The local language model produces data; the existing renderer
performs the trusted geometry creation. This experiment is NOT an enabled
production route or a claim of photorealistic 3D generation.
"""
import json, math
from creative_recipe import validate_recipe, SHAPES, TEXTURES

def object_schema(props):
    return {"type":"object","properties":props,"required":list(props),"additionalProperties":False}
def vec(lo,hi):
    return {"type":"array","minItems":3,"maxItems":3,"items":{"type":"number","minimum":lo,"maximum":hi}}
def array(items,n):
    return {"type":"array","minItems":1,"maxItems":n,"items":items}
def schema():
    ident={"type":"string","pattern":"^[A-Za-z0-9_-]{1,24}$"}
    materials=object_schema({"id":ident,"color":vec(0,1),"texture":{"type":"string","enum":list(TEXTURES)}})
    parts=object_schema({"name":ident,"shape":{"type":"string","enum":list(SHAPES)},"position":vec(-4,4),
                         "size":vec(.015,4),"rotation":vec(-180,180),"material":ident})
    return object_schema({"name":ident,"materials":array(materials,3),"parts":array(parts,8)})
PROMPT = (
    "Create a simple original civilian 3D prop as a single JSON object. No code, no instructions, no paths. "
    "Invent geometry to fit the described object, do not choose a predefined template. "
    "Coordinates in metres; X width, Y depth, Z up; position is the centre of each primitive, "
    "size is its full XYZ extent. Rotation in degrees about XYZ. Ground at z=0. "
    "Give distinct descriptive ASCII part names. Use 3-8 connected pieces where appropriate. "
    "Every material ID must be used. Choose clear materials and colours RGB 0 to 1. "
    "Output only keys name, materials, parts. Materials have id,color,texture. "
    "Parts have name,shape,position,size,rotation,material. This is an approximate concept sketch, not a realistic scan."
)
def convert(raw):
    if not isinstance(raw,dict) or set(raw)!={"name","materials","parts"}:
        raise ValueError("Invalid description")
    if not isinstance(raw["materials"],list) or not 1<=len(raw["materials"])<=3 or not isinstance(raw["parts"],list) or not 1<=len(raw["parts"])<=8:
        raise ValueError("Recipe budget exceeded")
    materials=[];parts=[]
    for m in raw["materials"]:
        if not isinstance(m,dict) or set(m)!={"id","color","texture"}:raise ValueError("Invalid material fields")
        texture=m["texture"]
        if texture not in TEXTURES:raise ValueError("Invalid texture")
        materials.append({**m,"roughness":.4 if texture=="metal" else .72,"metallic":.65 if texture=="metal" else 0})
    for p in raw["parts"]:
        if not isinstance(p,dict) or set(p)!={"name","shape","position","size","rotation","material"}:raise ValueError("Invalid part fields")
        if not all(isinstance(p.get(k),list) and len(p[k])==3 and all(type(v) in (float,int) and math.isfinite(v) for v in p[k]) for k in ("position","size","rotation")):
            raise ValueError("Invalid coordinates")
        if any(abs(x)>4 for x in p["position"]) or any(not .015<=x<=4 for x in p["size"]):
            raise ValueError("Outside concept budget")
        size=p["size"]
        parts.append({**p,"bevel":min(.004,min(size)*.12) if p["shape"] in ("box","cylinder") else 0})
    return validate_recipe({"name":raw["name"],"materials":materials,"parts":parts})
