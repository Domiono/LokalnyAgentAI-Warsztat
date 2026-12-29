"""Narrow deterministic supported prop requests; never execute model-generated code."""
import re
from creative_intent import explicit_creative, fold
from creative_templates import expand
KINDS=("bench","stool","table","crate","planter","bollard","streetlamp","fence","cabinet")
NOUN=(r"lawk(?:a|e|i|o|ami)?",r"stol(?:ek|ka|ki|ku)",r"stol(?:u|em|y|ow)?",r"skrzyni(?:a|e|i)?",r"donic(?:a|e|y|zka|zke|zki)",r"slup(?:ek|ka|ki|ku)",r"latarni(?:a|e|i)?",r"ogrodzeni(?:e|a|u)",r"szafk(?:a|e|i)")
SIZES=((1.5,.52,.86),(.38,.38,.45),(1.2,.7,.75),(.6,.4,.35),(.45,.45,.5),(.18,.18,.9),(1.2,.4,3.8),(1.8,.12,1.1),(.8,.4,.85))
MAT=(r"drewn(?:o|a|ian\w*)",r"metal(?:u|owy|owa|owej|owe|owego|owa\w*)?",r"kamien(?:ia|ny|na|nej|ne|nego)?",r"tkanin(?:a|y|e)")
SURF=("wood","metal","stone","fabric")
COLORS=(r"czerwon\w*",r"niebiesk\w*",r"zielon\w*",r"czarn\w*",r"bial\w*",r"brazow\w*",r"szar\w*")
RGB=((.55,.055,.04),(.055,.15,.55),(.06,.40,.16),(.035,.035,.035),(.88,.88,.84),(.31,.16,.07),(.37,.38,.39))
OTHER=r"(?:to|a|no|ok|dobrze|prosze|teraz|czy|mozesz|moglbys|moglabys|mi|chce|abys|zeby|bys|zrob(?:ic|isz|il|ila)?|stworz(?:yc|ysz|yl|yla)?|wygeneruj(?:esz)?|wygenerowac|przygotuj|przygotowac|utworz|zbuduj|generuj|model(?:u)?|3d|rekwizyt(?:u)?|prosty|prosta|proste|prostego|prostej|parkow\w*|kolor(?:ze|u)?|z|drewna|metalu|kamienia)"
def parse(text):
    if not isinstance(text,str) or len(text)>220 or explicit_creative(text)!="model3d":return None
    t=re.sub(r"[,.?!]+"," ",fold(text)).strip()
    kind=set();mat=set();color=set()
    for word in t.split():
        known=bool(re.fullmatch(OTHER,word))
        for patterns,result in ((NOUN,kind),(MAT,mat),(COLORS,color)):
            for i,p in enumerate(patterns):
                if re.fullmatch(p,word):result.add(i);known=True
        if not known:return None
    if len(kind)!=1 or len(mat)>1 or len(color)>1:return None
    k=next(iter(kind));surface=SURF[next(iter(mat))] if mat else "stone" if k==4 else "metal" if k in (5,6) else "wood"
    rgb=RGB[next(iter(color))] if color else RGB[5] if surface=="wood" else RGB[6]
    w,d,h=SIZES[k]
    return expand({"kind":KINDS[k],"width":w,"depth":d,"height":h,"primary_color":list(rgb),"secondary_color":[.18,.19,.20],"surface":surface})
