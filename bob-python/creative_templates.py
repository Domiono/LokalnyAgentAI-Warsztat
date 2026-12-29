"""Parametric civilian prop templates; the language model chooses dimensions/materials."""
from creative_recipe import validate_recipe,vec,num,ID
KINDS=("bench","stool","table","crate","planter","bollard","streetlamp","fence","cabinet")
TYPES=("wood","stone","metal","fabric","solid")
def template_schema():
    s={"type":"string"}
    def n(a,b):return {"type":"number","minimum":a,"maximum":b}
    def color():return {"type":"array","items":n(0,1),"minItems":3,"maxItems":3}
    props={"kind":{"type":"string","enum":list(KINDS)},"width":n(.12,12),"depth":n(.12,5),"height":n(.15,8),"primary_color":color(),"secondary_color":color(),"surface":{"type":"string","enum":list(TYPES)}}
    return {"type":"object","properties":props,"required":list(props),"additionalProperties":False}
def expand(spec):
    if not isinstance(spec,dict) or set(spec)!=set(template_schema()["properties"]):raise ValueError("Nieprawidłowe parametry szablonu.")
    k=spec["kind"];surface=spec["surface"]
    if k not in KINDS or surface not in TYPES:raise ValueError("Nieobsługiwany rodzaj.")
    w=num(spec["width"],.12,12,"szerokość");d=num(spec["depth"],.12,5,"głębokość");h=num(spec["height"],.15,8,"wysokość")
    primary=vec(spec["primary_color"],3,0,1,"kolor");secondary=vec(spec["secondary_color"],3,0,1,"kolor")
    mats=[{"id":"primary","color":primary,"texture":surface,"roughness":.72,"metallic":.65 if surface=="metal" else 0},{"id":"secondary","color":secondary,"texture":"metal","roughness":.45,"metallic":.65}]
    parts=[]
    def add(name,pos,size,mat="primary",shape="box",rot=None):
        size=[max(.015,float(q)) for q in size];parts.append({"name":name,"shape":shape,"position":[float(q) for q in pos],"size":size,"rotation":rot or [0,0,0],"material":mat,"bevel":min(.008,min(size)*.18) if shape=="box" else 0})
    if k in ("stool","table","bench"):
        top=max(.025,min(.07,h*.09))
        height=h if k!="bench" else max(.28,h*.52)
        # actual connected seat/legs; support points recessed inside board.
        if k=="bench":
            slats=3
            for i in range(slats):
                sd=d/slats*.95;add("seat_"+str(i),[0,-d/2+(i+.5)*d/slats,height-top/2],[w,sd,top])
        else:add("top",[0,0,height-top/2],[w,d,top])
        leg=max(.025,min(.085,min(w,d)*.13))
        for i,(x,y) in enumerate([(x,y) for x in (-w*.37,w*.37) for y in (-d*.36,d*.36)]):
            add("leg_"+str(i),[x,y,(height-top)/2],[leg,leg,height-top],"secondary")
        if k=="bench":
            bh=max(.15,h-height)
            for i,x in enumerate((-w*.37,w*.37)):add("back_support_"+str(i),[x,d*.40,height+bh/2],[leg,leg,bh+top],"secondary")
            for i in range(2):add("back_board_"+str(i),[0,d*.40,height+(i+.5)*bh/2],[w,.045,bh*.45])
    elif k=="crate":
        add("body",[0,0,h/2],[w,d,h])
        for i,x in enumerate((-w*.34,w*.34)):add("strap_"+str(i),[x,0,h/2],[w*.09,d+.02,h+.02],"secondary")
    elif k=="cabinet":
        add("body",[0,0,h/2],[w,d,h])
        for i,x in enumerate((-w*.25,w*.25)):
            add("door_"+str(i),[x,-d/2-.015,h/2],[w*.48,.03,h*.94]);add("handle_"+str(i),[x+w*.1,-d/2-.045,h*.53],[.024,.04,min(.14,h*.15)],"secondary")
    elif k=="planter":
        add("pot",[0,0,h/2],[w,d,h],"primary","cylinder")
        add("rim",[0,0,h*.93],[w*1.04,d*1.04,max(.035,h*.13)],"secondary","cylinder")
    elif k=="bollard":
        add("pole",[0,0,h/2],[w,d,h],"primary","cylinder")
        add("cap",[0,0,h],[w*1.04,d*1.04,max(.025,h*.09)],"secondary","sphere")
    elif k=="streetlamp":
        pole=max(.055,min(.2,w*.10))
        add("pole",[0,0,h*.46],[pole,pole,h*.92],"secondary","cylinder")
        add("base",[0,0,.07],[pole*2.7,pole*2.7,.14],"secondary","cylinder")
        add("arm",[w*.23,0,h*.86],[w*.5,pole,pole],"secondary")
        add("light_housing",[w*.46,0,h*.86],[w*.32,max(d*.45,pole*2),max(.04,h*.045)])
    elif k=="fence":
        thickness=max(.035,min(.12,d))
        for i,x in enumerate((-w*.46,w*.46)):add("post_"+str(i),[x,0,h/2],[thickness,thickness,h],"secondary")
        for i,z in enumerate((h*.35,h*.8)):add("rail_"+str(i),[0,0,z],[w,thickness,thickness])
    return validate_recipe({"name":k,"materials":mats,"parts":parts})
