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

# Plain text mode: no structured response_format/tool invocation. This short
# data protocol can be parsed independently of any model-produced code.
COMPACT_PROMPT = """Tworzysz przybliżony model 3D prostego oryginalnego przedmiotu cywilnego. Odpowiedz tylko wpisami NAME, MAT, PART i END. Nie pisz kodu i nie dodawaj komentarzy. Liczby dziesiętne zapisuj z kropką. Każdy wymiar w metrach, X szerokość, Y głębokość, Z pion. Pozycja to środek bryły. Rozmiar to pełne XYZ. Obroty XYZ w stopniach. Podłoże Z=0. Kolory R G B od 0 do 1. Maksymalnie 3 materiały i 8 części.
NAME nazwa
MAT id r g b wood|metal|stone|fabric|solid
PART nazwa box|cylinder|sphere|cone|torus x y z w d h rx ry rz material_id
END
Przykład formatu (nie kopiuj kształtu z przykładu):
NAME low_platform
MAT wood 0.4 0.2 0.1 wood
PART slab box 0 0 0.05 0.4 0.3 0.1 0 0 0 wood
END
Wymyśl nowe części zgodne z opisem użytkownika. Bryły mają się stykać, nie wisieć w powietrzu. Użyj krótkich unikatowych nazw ASCII. Nie wybieraj gotowego szablonu."""
def parse_compact(text):
    if not isinstance(text,str) or len(text)>8000:raise ValueError("Invalid text size")
    lines=[x.strip() for x in text.strip().splitlines() if x.strip()]
    if lines and lines[0] in ("\x60\x60\x60","\x60\x60\x60text") and lines[-1]=="\x60\x60\x60":lines=lines[1:-1]
    if not 4<=len(lines)<=13 or lines[-1]!="END":raise ValueError("Incomplete compact recipe")
    name=lines[0].split()
    if len(name)!=2 or name[0]!="NAME":raise ValueError("Missing NAME")
    raw={"name":name[1],"materials":[],"parts":[]}
    part_started=False
    for line in lines[1:-1]:
        fields=line.split()
        if fields[0]=="MAT" and len(fields)==6 and not part_started:
            raw["materials"].append({"id":fields[1],"color":list(map(float,fields[2:5])),"texture":fields[5]})
        elif fields[0]=="PART" and len(fields)==13:
            part_started=True
            vals=list(map(float,fields[3:12]))
            raw["parts"].append({"name":fields[1],"shape":fields[2],"position":vals[:3],"size":vals[3:6],"rotation":vals[6:9],"material":fields[12]})
        else:raise ValueError("Unexpected line or field count")
    return convert(raw)

# Alternate centimetre protocol: simpler numeric representation for a coding model.
CM_PROMPT = """Create an original simple 3D prop from the user's Polish description. Output ONLY these data lines. No markdown, prose, code or commands. Units: CENTIMETRES. X width, Y depth, Z up. Location is the CENTRE of each part. Width depth height are FULL extents. Rest the object on the ground Z=0. Stack or connect parts by calculating centers; do not put every center at zero. Use distinct names, 1-3 materials and 3-8 parts. RGB 0..1. Rotation degrees. Shape: box/cylinder/sphere/cone/torus.
NAME object_name
MAT material_id texture r g b
PART shape part_name x y z width depth height rx ry rz material_id
END
Example (only illustrates positioning for a sign):
NAME sign
MAT iron metal 0.3 0.3 0.3
MAT wood wood 0.5 0.3 0.1
PART cylinder base 0 0 2 16 16 4 0 0 0 iron
PART cylinder post 0 0 17 3 3 26 0 0 0 iron
PART box panel 0 0 35 18 2 10 0 0 0 wood
END
Now design the requested object, not the example. Use calculation, clear materials and actual approximate dimensions."""
def parse_cm(text):
    if not isinstance(text,str) or len(text)>8000:raise ValueError("Invalid text size")
    lines=[x.strip() for x in text.strip().splitlines() if x.strip()]
    if lines and lines[0] in ("```","```text") and lines[-1]=="```":lines=lines[1:-1]
    if not 4<=len(lines)<=13 or lines[-1]!="END":raise ValueError("Incomplete cm recipe")
    name=lines[0].split()
    if len(name)!=2 or name[0]!="NAME":raise ValueError("Missing NAME")
    raw={"name":name[1],"materials":[],"parts":[]}
    part_started=False
    for line in lines[1:-1]:
        fields=line.split()
        if fields[0]=="MAT" and len(fields)==6 and not part_started:
            raw["materials"].append({"id":fields[1],"texture":fields[2],"color":list(map(float,fields[3:6]))})
        elif fields[0]=="PART" and len(fields)==13:
            part_started=True
            vals=list(map(float,fields[3:12]))
            raw["parts"].append({"shape":fields[1],"name":fields[2],"position":[n/100 for n in vals[:3]],"size":[n/100 for n in vals[3:6]],"rotation":vals[6:9],"material":fields[12]})
        else:raise ValueError("Unexpected line or field count")
    return convert(raw)

# Relation protocol: model selects parts and dimensions, deterministic code
# solves attachment positions and floor height. This is not a noun template.
REL_PROMPT = """Design a simple original civilian 3D prop from the Polish request. Output ONLY these lines, no explanation. Dimensions in CENTIMETRES. X is width, Y depth, Z height. Choose each part and material yourself. The software computes positions; do not write coordinates. Sum vertical sizes to target total height. Colours RGB 0..1. Texture only wood/metal/stone/fabric/solid (use solid for plastic). Shapes box/cylinder/sphere/cone/torus. Root must be the first part, relationship GROUND, parent none. Following parts attach to an earlier part. TOP sits above parent's upper face. TOPLEFT/TOPRIGHT/TOPFRONT/TOPBACK sit above and align to the corresponding edge of parent. LEFT/RIGHT/FRONT/BACK touch parent's side face and align vertical centres. Angles XYZ degrees; use 0 0 0 unless tilted. Distinct short ASCII names. 3-8 parts.
NAME object
MAT id texture r g b
PART name shape width depth height rx ry rz material parent relation
END
Example syntax, decorative stack 12 cm wide, 9 cm tall:
NAME decoration
MAT stone stone 0.6 0.6 0.5
MAT gold metal 0.8 0.6 0.2
PART pedestal box 12 12 3 0 0 0 stone none GROUND
PART middle cylinder 8 8 4 0 0 0 stone pedestal TOP
PART tip sphere 2 2 2 0 0 0 gold middle TOP
END
Do not copy the decoration. Design the requested prop using its actual named roles and dimensions."""
def parse_rel(text):
    from sketch_renderer059 import _rotation, _bound
    if not isinstance(text,str) or len(text)>8000:raise ValueError("Invalid text size")
    lines=[x.strip() for x in text.strip().splitlines() if x.strip()]
    if lines and lines[0] in ("\x60\x60\x60","\x60\x60\x60text") and lines[-1]=="\x60\x60\x60":lines=lines[1:-1]
    if not 4<=len(lines)<=13 or lines[-1]!="END":raise ValueError("Incomplete relation recipe")
    name=lines[0].split()
    if len(name)!=2 or name[0]!="NAME":raise ValueError("Missing NAME")
    raw={"name":name[1],"materials":[],"parts":[]};extents={}
    for line in lines[1:-1]:
        fields=line.split()
        if fields[0]=="MAT" and len(fields)==6 and not extents:
            raw["materials"].append({"id":fields[1],"texture":fields[2],"color":list(map(float,fields[3:6]))})
        elif fields[0]=="PART" and len(fields)==12:
            _,name,shape,*tail=fields;vals=list(map(float,tail[:6]));mat,parent,relation=tail[6:]
            if name in extents or shape not in SHAPES or not all(math.isfinite(x) for x in vals):raise ValueError("Invalid part")
            size=[v/100 for v in vals[:3]];rotation=vals[3:]
            if any(not .015<=v<=4 for v in size) or any(abs(v)>180 for v in rotation):raise ValueError("Invalid size/angle")
            geom={"shape":shape,"bevel":min(.004,min(size)*.12) if shape in ("box","cylinder") else 0}
            r=_rotation(rotation);half=[x/2 for x in size]
            e=[_bound(geom,r,half,tuple(1.0 if a==axis else 0.0 for a in range(3))) for axis in range(3)]
            if not extents:
                if parent!="none" or relation!="GROUND":raise ValueError("Root attachment")
                xyz=[0,0,e[2]]
            else:
                if parent not in extents:raise ValueError("Missing earlier parent")
                q,pe=extents[parent];xyz=list(q)
                if relation.startswith("TOP") and relation in ("TOP","TOPLEFT","TOPRIGHT","TOPFRONT","TOPBACK"):
                    xyz[2]+=pe[2]+e[2]
                    if relation=="TOPLEFT":xyz[0]+=-pe[0]+e[0]
                    if relation=="TOPRIGHT":xyz[0]+=pe[0]-e[0]
                    if relation=="TOPFRONT":xyz[1]+=-pe[1]+e[1]
                    if relation=="TOPBACK":xyz[1]+=pe[1]-e[1]
                elif relation in ("LEFT","RIGHT","FRONT","BACK"):
                    axis=0 if relation in ("LEFT","RIGHT") else 1
                    xyz[axis]+=(-1 if relation in ("LEFT","FRONT") else 1)*(pe[axis]+e[axis])
                else:raise ValueError("Unknown relation")
            extents[name]=(xyz,e)
            raw["parts"].append({"name":name,"shape":shape,"position":xyz,"size":size,"rotation":rotation,"material":mat})
        else:raise ValueError("Unexpected line or field count")
    return convert(raw)
