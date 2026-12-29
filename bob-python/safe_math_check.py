"""Pure, bounded AST arithmetic verification for explicitly supplied examples.
Never executes imported code, functions, eval or arbitrary syntax.
"""
import ast,math,operator,re,unicodedata
OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod}
U={ast.UAdd:lambda x:x,ast.USub:operator.neg}
def _num(value):
    if type(value) not in (int,float) or not math.isfinite(value) or abs(value)>1e12:raise ValueError("outside bounded range")
    return value
def _eval(node,env,depth=0):
    if depth>20:raise ValueError("complex expression")
    if isinstance(node,ast.Constant):return _num(node.value)
    if isinstance(node,ast.Name) and node.id in env:return _num(env[node.id])
    if isinstance(node,ast.BinOp) and type(node.op) in OPS:return _num(OPS[type(node.op)](_eval(node.left,env,depth+1),_eval(node.right,env,depth+1)))
    if isinstance(node,ast.UnaryOp) and type(node.op) in U:return _num(U[type(node.op)](_eval(node.operand,env,depth+1)))
    raise ValueError("not a pure bounded arithmetic expression")
def pure_functions(code,args):
    result=[]
    try:tree=ast.parse(code)
    except SyntaxError:return result
    for node in tree.body:
        if not isinstance(node,ast.FunctionDef) or node.decorator_list or node.args.posonlyargs or node.args.kwonlyargs or node.args.vararg or node.args.kwarg or node.args.defaults or len(node.args.args)!=len(args):continue
        statements=node.body
        if statements and isinstance(statements[0],ast.Expr) and isinstance(statements[0].value,ast.Constant) and isinstance(statements[0].value.value,str):statements=statements[1:]
        if len(statements)!=1 or not isinstance(statements[0],ast.Return):continue
        try:value=_eval(statements[0].value,dict(zip([a.arg for a in node.args.args],args)))
        except (ValueError,TypeError,ZeroDivisionError,OverflowError):continue
        result.append((node.name,value,statements[0].lineno))
    return result
def explicit_case(text,source):
    t=''.join(c for c in unicodedata.normalize("NFKD",text.lower().replace("ł","l")) if not unicodedata.combining(c))
    number=r"(-?\d+(?:[.,]\d+)?)"
    # Intentionally narrow: the user's two inputs and both outputs are explicit.
    m=re.search(r"(?:dodaj\w*|odejm\w*|mnoz\w*|dziele|licze)\s+"+number+r"\s+(?:i|oraz|od|przez|razy)\s+"+number+r"[^.?!]{0,80}?(?:pokazuje|zwraca|wychodzi|wynosi)\s+"+number+r"\s+zamiast\s+"+number,t)
    if m:args=[float(x.replace(",",".")) for x in m.groups()[:2]];actual,expected=[float(x.replace(",",".")) for x in m.groups()[2:]]
    else:
        # "rabat 10 procent ... zapłacić 90 zamiast 110 przy cenie 100"
        m=re.search(r"rabat\s+(dziesiec|\d+(?:[.,]\d+)?)\s*(?:%|procent)[\s\S]{0,120}?(?:zaplacic|wynosic)\s+"+number+r"\s+zamiast\s+"+number+r"\s+przy cenie\s+"+number,t)
        if not m:return None
        discount,expected,actual,price=m.groups()
        args=[float(price.replace(",",".")),(10 if discount=="dziesiec" else float(discount.replace(",",".")))/100]
        actual,expected=float(actual.replace(",",".")),float(expected.replace(",","."))
    if actual==expected or any(abs(x)>1e9 for x in args+[actual,expected]):return None
    candidates=[(n,v,l) for n,v,l in pure_functions(source,args) if math.isclose(v,actual,rel_tol=1e-9,abs_tol=1e-9)]
    if len(candidates)!=1:return None
    n,v,line=candidates[0];return {"function":n,"args":args,"actual":v,"expected":expected,"line":line}
def verify_patch(source,case):
    if case.get("kind")=="cup":
        old=case["original"].splitlines();new=source.splitlines();i=case["line"]-1
        return len(old)==len(new) and all(a==b for j,(a,b) in enumerate(zip(old,new)) if j!=i) and new[i].strip()==case["replacement"]
    if case.get("kind")=="grounding":
        for sample in case["samples"]:
            matches=[v for n,v,_,_ in gd_pure_functions(source,sample["args"]) if n==case["function"]]
            if len(matches)!=1 or not math.isclose(matches[0],sample["expected"],rel_tol=1e-9,abs_tol=1e-9):return False
        return True
    matches=[v for n,v,_ in pure_functions(source,case["args"]) if n==case["function"]]
    return len(matches)==1 and math.isclose(matches[0],case["expected"],rel_tol=1e-9,abs_tol=1e-9)

def gd_pure_functions(code,args):
    """Recognize only single-return GDScript functions, never run scripts."""
    rows=[];lines=code.splitlines()
    for i,line in enumerate(lines):
        m=re.fullmatch(r"func\s+([A-Za-z_]\w*)\(([^()]*)\)(?:\s*->\s*(?:float|int))?\s*:\s*",line)
        if not m:continue
        params=[];ok=True
        for p in (m.group(2).split(",") if m.group(2).strip() else []):
            z=re.fullmatch(r"\s*([A-Za-z_]\w*)(?:\s*:\s*(?:float|int))?\s*",p)
            if not z:ok=False;break
            params.append(z.group(1))
        if not ok or len(params)!=len(args) or len(set(params))!=len(params):continue
        j=i+1
        while j<len(lines) and not lines[j].strip():j+=1
        if j>=len(lines):continue
        ret=re.fullmatch(r"[ \t]+return\s+(.+?)\s*",lines[j])
        if not ret:continue
        # refuse additional statements or complex expressions
        following=next((x for x in lines[j+1:] if x.strip()),"")
        if following and following[0].isspace():continue
        try:v=_eval(ast.parse(ret.group(1),mode="eval").body,dict(zip(params,args)))
        except (ValueError,SyntaxError,ZeroDivisionError,OverflowError,TypeError):continue
        rows.append((m.group(1),v,j+1,params))
    return rows

def grounding_case(text,source):
    t=''.join(c for c in unicodedata.normalize("NFKD",text.lower().replace("ł","l")) if not unicodedata.combining(c))
    # Specific, user-stated invariant: feet should meet the ground, not float.
    if not (re.search(r"\b(stopy|stopa|piety|pieta)\b",t) and re.search(r"\b(podloza|ziemi|podlozu|grunt\w*)\b",t) and re.search(r"\b(wisi|wisza|wisiec|powietrzu|nad ziemia|nie dotykaja|nie dotykac)\b",t)):return None
    samples=[0.0,2.5];r1=gd_pure_functions(source,[samples[0]]);r2=gd_pure_functions(source,[samples[1]])
    hits=[]
    for n,v,line,params in r1:
        if not re.search(r"ground|foot|sole|contact",n,re.I) or len(params)!=1 or not re.search(r"ground|floor|terrain",params[0],re.I):continue
        matches=[w for name,w,_,p in r2 if name==n and p==params]
        if len(matches)==1 and 0.005<v-samples[0]<=0.5 and 0.005<matches[0]-samples[1]<=0.5:
            hits.append({"kind":"grounding","parameter":params[0],"function":n,"args":[samples[0]],"actual":v,"expected":samples[0],"line":line,"samples":[{"args":[samples[0]],"actual":v,"expected":samples[0]},{"args":[samples[1]],"actual":matches[0],"expected":samples[1]}]})
    return hits[0] if len(hits)==1 else None

def cup_case(task,source):
    t=''.join(c for c in unicodedata.normalize("NFKD",task.lower().replace("ł","l")) if not unicodedata.combining(c))
    if not (re.search(r"\b(kubek|kubka|kubki|kubkiem)\b",t) and re.search(r"\b(ida|idzie|chod\w*|walk\w*)\b",t) and re.search(r"pionow\w*",t) and re.search(r"skos\w*|przechyl\w*|pochyl\w*",t)):return None
    lines=source.splitlines();matches=[]
    for i,line in enumerate(lines):
        f=re.fullmatch(r'func\s+([A-Za-z_]\w*)\(\s*([A-Za-z_]\w*)\s*:\s*String\s*\)\s*->\s*float\s*:\s*',line)
        if not f or not re.search(r"cup|mug",f.group(1),re.I) or not re.search(r"angle|tilt|rotation",f.group(1),re.I):continue
        for j in range(i+1,len(lines)-1):
            if lines[j].strip() and not lines[j][0].isspace():break
            cond=re.fullmatch(r'([ \t]+)if\s+'+re.escape(f.group(2))+r'\s*==\s*["\'](?:walking|walk)["\']\s*:\s*',lines[j])
            if not cond:continue
            ret=re.fullmatch(r'([ \t]+)return\s+(-?\d+(?:\.\d+)?)\s*',lines[j+1])
            if not ret or len(ret.group(1))<=len(cond.group(1)):continue
            v=float(ret.group(2))
            if not 0.1<abs(v)<=180:continue
            # Single literal return in the explicitly named walking branch.
            following=next((x for x in lines[j+2:] if x.strip()),"")
            if following and len(following)-len(following.lstrip())>len(cond.group(1)):continue
            matches.append({"kind":"cup","function":f.group(1),"args":["walking"],"actual":v,"expected":0.0,"line":j+2,"original":source,"replacement":"return 0.0"})
    return matches[0] if len(matches)==1 else None
