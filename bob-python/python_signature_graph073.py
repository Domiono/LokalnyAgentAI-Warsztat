"""Bounded static cross-file Python call binding. Never import or execute project code.
AST + CPython symtable + constructed inspect.Signature. Conventional root/src
packages with inert __init__, explicit imports, unique undecorated definitions.
This describes a conflict with visible source, not a proven runtime cause.
"""
import ast,inspect,keyword,symtable
from collections import Counter,defaultdict
from pathlib import PurePosixPath
MAX_FILES=40;MAX_FILE=80000;MAX_TOTAL=2000000;MAX_NODES=60000;MAX_CALLS=500;MAX_FINDINGS=100
DYNAMIC={'exec','eval','globals','locals','__import__','setattr','delattr','vars','getattr'}
DYN_ATTR={'__dict__','__getattr__','__getattribute__','import_module','reload','modules','__defaults__','__kwdefaults__','__code__','__signature__','__wrapped__'}
P=inspect.Parameter
SENTINEL=object()
def ident(x):return isinstance(x,str) and 1<=len(x)<=80 and x.isidentifier() and not keyword.iskeyword(x)
def chain(n):
    out=[]
    while isinstance(n,ast.Attribute) and len(out)<8:out.append(n.attr);n=n.value
    return (n.id,tuple(reversed(out))) if isinstance(n,ast.Name) else (None,())
def inert_init(tree):
    return not tree.body or (len(tree.body)==1 and isinstance(tree.body[0],ast.Expr) and isinstance(tree.body[0].value,ast.Constant) and isinstance(tree.body[0].value.value,str))
def modname(path,paths):
    parts=path.split('/')
    if len(parts)>8 or len(path)>160 or any(x in ('','.','..') for x in parts) or not path.endswith('.py'):return None
    if parts[0]=='src' and len(parts)>1 and 'src/__init__.py' not in paths:prefix=['src'];parts=parts[1:]
    else:prefix=[]
    for i in range(1,len(parts)):
        if '/'.join(prefix+parts[:i]+['__init__.py']) not in paths:return None
    modules=parts[:-1]+([] if parts[-1]=='__init__.py' else [parts[-1][:-3]])
    return '.'.join(modules) if modules and all(ident(x) for x in modules) else None
class ModuleBindings(ast.NodeVisitor):
    """Count bindings in module scope only (including compound statements)."""
    def __init__(self):self.names=Counter()
    def visit_Name(self,n):
        if isinstance(n.ctx,(ast.Store,ast.Del)):self.names[n.id]+=1
    def visit_Import(self,n):
        for a in n.names:self.names[a.asname or a.name.split('.')[0]]+=1
    def visit_ImportFrom(self,n):
        for a in n.names:self.names[a.asname or a.name]+=1
    def visit_FunctionDef(self,n):self.names[n.name]+=1
    visit_AsyncFunctionDef=visit_FunctionDef
    def visit_ClassDef(self,n):self.names[n.name]+=1
    def visit_Lambda(self,n):pass
    def visit_ListComp(self,n):pass
    visit_SetComp=visit_DictComp=visit_GeneratorExp=visit_ListComp
    def visit_ExceptHandler(self,n):
        if n.name:self.names[n.name]+=1
        self.generic_visit(n)
    def visit_MatchAs(self,n):
        if n.name:self.names[n.name]+=1
        self.generic_visit(n)
    def visit_MatchStar(self,n):
        if n.name:self.names[n.name]+=1
    def visit_MatchMapping(self,n):
        if n.rest:self.names[n.rest]+=1
        self.generic_visit(n)
def signature(n):
    a=n.args;pos=a.posonlyargs+a.args;ps=[];required=len(pos)-len(a.defaults)
    try:
        for i,k in enumerate(pos):ps.append(P(k.arg,P.POSITIONAL_ONLY if i<len(a.posonlyargs) else P.POSITIONAL_OR_KEYWORD,default=P.empty if i<required else SENTINEL))
        if a.vararg:ps.append(P(a.vararg.arg,P.VAR_POSITIONAL))
        for k,d in zip(a.kwonlyargs,a.kw_defaults):ps.append(P(k.arg,P.KEYWORD_ONLY,default=P.empty if d is None else SENTINEL))
        if a.kwarg:ps.append(P(a.kwarg.arg,P.VAR_KEYWORD))
        if len(ps)>40 or any(not ident(x.name) for x in ps):return None
        return inspect.Signature(ps)
    except (ValueError,TypeError):return None
def constructor_signature(node):
    """Plain class only; exclude inheritance, metaclass, decorators and descriptors."""
    if node.bases or node.keywords or node.decorator_list or getattr(node,'type_params',[]):return None
    methods={}
    for n in node.body:
        if isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str) and n is node.body[0]:continue
        if not isinstance(n,ast.FunctionDef) or n.decorator_list or n.name in methods or (n.name.startswith('__') and n.name!='__init__'):return None
        methods[n.name]=n
    init=methods.get('__init__')
    if init is None:return None
    sig=signature(init)
    if sig is None:return None
    params=list(sig.parameters.values())
    if not params or params[0].kind not in (P.POSITIONAL_ONLY,P.POSITIONAL_OR_KEYWORD) or params[0].default is not P.empty:return None
    return (init.lineno,sig.replace(parameters=params[1:]))

def class_escapes(parsed,modules):
    """Hold visible class/module aliases escaping direct use or mutating class shape.
    Static only: external runtime code may still change classes; no claim otherwise.
    """
    unsafe_classes=set()
    if not any(m['classes'] for m in parsed.values()):return unsafe_classes
    for path,m in parsed.items():
        parents={id(c):n for n in ast.walk(m['tree']) for c in ast.iter_child_nodes(n)}
        # A class reference in its own declaration module may escape or be
        # rebound through an alias; direct calls are the only accepted use.
        refs={name:('class',path,name,()) for name in m['classes']}
        for root,entry in m['aliases'].items():
            kind,target,tail,_=entry
            if kind=='function' and tail in parsed[target]['classes']:
                refs[root]=('class',target,tail,())
            elif kind=='module' and parsed[target]['classes']:
                refs[root]=('module',target,None,tail)
        # Rebinding via imported aliases not present in the unique map is
        # ambiguous; conservatively hold all target constructors.
        for n in m['tree'].body:
            if isinstance(n,ast.ImportFrom):
                mod=absol(n.module,n.level,m['package']);target=modules.get(mod)
                if target:
                    for a in n.names:
                        if a.name in parsed[target]['classes'] and (a.asname or a.name) not in refs:unsafe_classes.add((target,a.name))
            elif isinstance(n,ast.Import):
                for a in n.names:
                    target=modules.get(a.name)
                    if target and (a.asname or a.name.split('.')[0]) not in refs:
                        unsafe_classes.update((target,k) for k in parsed[target]['classes'])
        for n in ast.walk(m['tree']):
            if isinstance(n,ast.Attribute) and isinstance(n.ctx,(ast.Store,ast.Del)) and n.attr in ('__init__','__new__','__class__','__bases__','__mro__','__signature__'):
                unsafe_classes.update((q,k) for q,t in parsed.items() for k in t['classes'])
            if not isinstance(n,ast.Name) or not isinstance(n.ctx,ast.Load) or n.id not in refs:continue
            kind,target,name,tail=refs[n.id];parent=parents.get(id(n));cur=n;attrs=[]
            while isinstance(parent,ast.Attribute) and parent.value is cur:
                attrs.append(parent.attr);cur=parent;parent=parents.get(id(cur))
            direct=isinstance(parent,ast.Call) and parent.func is cur
            if kind=='class':
                if attrs or not direct:unsafe_classes.add((target,name))
            elif len(attrs)<=len(tail) or tuple(attrs[:len(tail)])!=tail:
                unsafe_classes.update((target,k) for k in parsed[target]['classes'])
            else:
                name=attrs[len(tail)]
                if name in parsed[target]['classes'] and (len(attrs)!=len(tail)+1 or not direct):unsafe_classes.add((target,name))
    return unsafe_classes

def bind(sig,n):
    if len(n.args)+len(n.keywords)>40 or any(isinstance(x,ast.Starred) for x in n.args) or any(x.arg is None for x in n.keywords):return None
    kw=[x.arg for x in n.keywords]
    if any(not ident(k) for k in kw):return None
    # Duplicate named tokens are invalid Python call syntax; keep lexical parse
    # responsibility with existing syntax check; avoid fabricating dict bind.
    if len(set(kw))<len(kw):return None
    params=list(sig.parameters.values());pos=[p for p in params if p.kind in (P.POSITIONAL_ONLY,P.POSITIONAL_OR_KEYWORD)];kwparams={p.name:p for p in params if p.kind in (P.POSITIONAL_OR_KEYWORD,P.KEYWORD_ONLY)};posonly={p.name for p in pos if p.kind==P.POSITIONAL_ONLY};vararg=any(p.kind==P.VAR_POSITIONAL for p in params);varkw=any(p.kind==P.VAR_KEYWORD for p in params)
    # inspect.Signature.bind has historical differences for posonly defaults +
    # **kwargs with an equal name. Do not extrapolate on that unusual case.
    if varkw and posonly.intersection(kw):return None
    used={p.name for p in pos[:len(n.args)]};issues=[]
    if len(n.args)>len(pos) and not vararg:issues.append('too_many_positional')
    for k in kw:
        if k in posonly:issues.append('positional_only:'+k)
        elif k in kwparams:
            if k in used:issues.append('duplicate:'+k)
            else:used.add(k)
        elif not varkw:issues.append('unexpected:'+k)
    for p in params:
        if p.kind not in (P.VAR_POSITIONAL,P.VAR_KEYWORD) and p.default is P.empty and p.name not in used:issues.append('missing:'+p.name)
    try:sig.bind(*([SENTINEL]*len(n.args)),**{k:SENTINEL for k in kw});bad=False
    except TypeError:bad=True
    if bad!=bool(issues):return None # only corroborated structural facts
    return tuple(issues)
def absol(module,level,caller_package):
    if level==0:return module or ''
    parts=caller_package.split('.') if caller_package else []
    if not parts or level>len(parts):return None
    parts=parts[:len(parts)-level+1]
    if module:parts+=module.split('.')
    return '.'.join(parts)
def unsafe(nodes,import_names):
    for n in nodes:
        if isinstance(n,(ast.Global,ast.Nonlocal,ast.NamedExpr)):return True
        if isinstance(n,ast.ImportFrom) and any(x.name=='*' for x in n.names):return True
        if isinstance(n,ast.Call):
            b,a=chain(n.func)
            if b in DYNAMIC or (a and a[-1] in DYN_ATTR):return True
        if isinstance(n,ast.Attribute):
            b,a=chain(n)
            if n.attr in DYN_ATTR or (isinstance(n.ctx,(ast.Store,ast.Del)) and b in import_names):return True
        if isinstance(n,ast.Import) and any(a.name.split('.')[0] in ('importlib',) for a in n.names):return True
        if isinstance(n,ast.ImportFrom) and (n.module or '').split('.')[0]=='importlib':return True
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name in ('__getattr__','__dir__'):return True
    return False
def inspect_sources(paths,sources):
    """Return bounded structured facts; caller owns exact snapshot/authorization."""
    result={'checked':0,'unresolved':0,'unsupported_modules':0,'limited':False,'findings':[]}
    if not isinstance(sources,dict) or not isinstance(paths,(set,list,tuple)):raise ValueError('scope')
    paths=set(paths);py={p:s for p,s in sources.items() if isinstance(p,str) and p.endswith('.py')}
    if not py:return result
    if len(py)>MAX_FILES or any(p not in paths or not isinstance(s,str) or len(s.encode('utf-8'))>MAX_FILE for p,s in py.items()) or sum(len(s.encode('utf-8')) for s in py.values())>MAX_TOTAL:
        result['limited']=True;return result
    # Build exact module map from actual inventory. Ambiguous case-folded names
    # and any duplicated conventional root package ancestry are held.
    names=defaultdict(list);parsed={};count=0
    for p,body in sorted(py.items()):
        name=modname(p,paths)
        if not name:result['unsupported_modules']+=1;continue
        names[name.casefold()].append((name,p))
        try:
            tree=ast.parse(body);tab=symtable.symtable(body,p,'exec');nodes=list(ast.walk(tree));count+=len(nodes)
            if count>MAX_NODES:result['limited']=True;return result
            binds=ModuleBindings();binds.visit(tree)
            imports={a.asname or (a.name.split('.')[0] if isinstance(n,ast.Import) else a.name) for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom)) for a in n.names}
            dynamic=unsafe(nodes,imports)
            parsed[p]={'name':name,'tree':tree,'table':tab,'binds':binds.names,'unsafe':dynamic,'dynamic':dynamic,'init':p.endswith('/__init__.py'),'defs':{},'classes':set(),'aliases':{},'imports':imports,'deps':set()}
        except (SyntaxError,ValueError,TypeError,RecursionError):result['unsupported_modules']+=1
    ambiguous={k for k,v in names.items() if len(v)!=1}
    # Native extension or module/package collision in visible scope: no guessing.
    for name,pairs in names.items():
        for original,p in pairs:
            prefix=p[:-12] if p.endswith('/__init__.py') else p[:-3]
            if any(q.startswith(prefix+'.') and q.endswith(('.so','.pyd','.dll')) for q in paths):ambiguous.add(name)
    def conflicted(name):return any('.'.join(name.casefold().split('.')[:i]) in ambiguous for i in range(1,len(name.split('.'))+1))
    modules={}
    for p,m in parsed.items():
        if conflicted(m['name']):m['unsafe']=True
        if m['init'] and not inert_init(m['tree']):m['unsafe']=True
        modules[m['name']]=p
    for p,m in parsed.items():
        name=m['name'];pkg=name if m['init'] else name.rpartition('.')[0];m['package']=pkg
        for i in range(1,len(pkg.split('.'))+1) if pkg else ():
            q=modules.get('.'.join(pkg.split('.')[:i]));
            if not q or not parsed[q]['init'] or parsed[q]['unsafe']:m['unsafe']=True
        for n in m['tree'].body:
            if isinstance(n,ast.FunctionDef) and not n.decorator_list and m['binds'][n.name]==1 and ident(n.name):
                sig=signature(n)
                if sig is not None:m['defs'][n.name]=(n.lineno,sig)
            elif isinstance(n,ast.ClassDef) and m['binds'][n.name]==1 and ident(n.name):
                decl=constructor_signature(n)
                if decl is not None:m['defs'][n.name]=decl;m['classes'].add(n.name)

    def getmod(name):
        p=modules.get(name) if name and not conflicted(name) else None
        return p if p is not None else None
    for p,m in parsed.items():
        for n in m['tree'].body:
            if isinstance(n,ast.Import):
                for a in n.names:
                    root=a.asname or a.name.split('.')[0];target=getmod(a.name)
                    if target:m['deps'].add(target)
                    if m['binds'][root]==1 and target and root!='*':m['aliases'][root]=('module',target,tuple() if a.asname else tuple(a.name.split('.')[1:]),n.lineno)
            elif isinstance(n,ast.ImportFrom):
                name=absol(n.module,n.level,m['package']);target=getmod(name)
                if target:m['deps'].add(target)
                for a in n.names:
                    root=a.asname or a.name
                    if m['binds'][root]!=1 or not target or root=='*':continue
                    t=parsed[target];child=getmod(name+'.'+a.name)
                    if a.name in t['defs'] and child is None:m['aliases'][root]=('function',target,a.name,n.lineno)
                    elif t['init'] and child is not None and a.name not in t['defs']:m['aliases'][root]=('module',child,(),n.lineno);m['deps'].add(child)
    for target,name in class_escapes(parsed,modules):
        parsed[target]['defs'].pop(name,None)
    # Visible module alias monkeypatch/dynamic code may alter an imported
    # provider even if the caller imports it independently. Do not diagnose
    # bindings in this connected local dependency component as exact.
    risky=list(p for p,m in parsed.items() if m['dynamic']);seen=set()
    while risky:
        p=risky.pop()
        if p in seen:continue
        seen.add(p);parsed[p]['unsafe']=True;risky.extend(parsed[p]['deps']-seen)
    # A cycle may expose partially initialized modules; no binding certainty.
    visited=set();active=[];cyclic=set()
    def walk(p):
        if p in active:cyclic.update(active[active.index(p):]);return
        if p in visited:return
        active.append(p)
        for q in parsed[p]['deps']:walk(q)
        active.pop();visited.add(p)
    for p in parsed:walk(p)
    for p in cyclic:parsed[p]['unsafe']=True
    # Explicit local import dependency of unsafe module invalidates connected
    # importer. Unrelated unsupported files do not invent runtime causality.
    for _ in range(len(parsed)):
        changed=False
        for m in parsed.values():
            if not m['unsafe'] and any(parsed[q]['unsafe'] for q in m['deps']):m['unsafe']=True;changed=True
        if not changed:break
    class Calls(ast.NodeVisitor):
        def __init__(self,path,m):self.path=path;self.m=m;self.table=m['table']
        def visit_FunctionDef(self,n):
            names=[t for t in self.table.get_children() if t.get_name()==n.name and t.get_lineno()==n.lineno and t.get_type()=='function']
            if len(names)!=1 or n.decorator_list:result['unresolved']+=1;return
            old=self.table;self.table=names[0]
            try:
                for st in n.body:self.visit(st)
            finally:self.table=old
        visit_AsyncFunctionDef=visit_FunctionDef
        def visit_ClassDef(self,n):result['unresolved']+=1
        def visit_Lambda(self,n):result['unresolved']+=1
        def visit_ListComp(self,n):result['unresolved']+=1
        visit_SetComp=visit_DictComp=visit_GeneratorExp=visit_ListComp
        def visit_Call(self,n):
            if result['checked']>=MAX_CALLS:result['limited']=True;return
            root,attrs=chain(n.func)
            if root in self.m['imports']:
                try:global_name=self.table is self.m['table'] or self.table.lookup(root).is_global()
                except KeyError:global_name=False
                ref=self.m['aliases'].get(root) if global_name else None
                decl=None
                if ref:
                    kind,target,tail,import_line=ref;t=parsed[target]
                    if not t['unsafe'] and n.lineno>import_line:
                        if kind=='function' and not attrs:decl=t['defs'].get(tail);fn=tail
                        elif kind=='module' and len(attrs)==len(tail)+1 and attrs[:-1]==tail:fn=attrs[-1];decl=t['defs'].get(fn)
                if decl is None:result['unresolved']+=1
                else:
                    issues=bind(decl[1],n)
                    if issues is None:result['unresolved']+=1
                    else:
                        result['checked']+=1
                        if issues:
                            if len(result['findings'])>=MAX_FINDINGS:result['limited']=True
                            else:result['findings'].append({'path':self.path,'line':n.lineno,'target':target,'decl':decl[0],'function':fn,'issues':list(issues)})
            self.generic_visit(n)
    for p,m in sorted(parsed.items()):
        if m['unsafe']:result['unsupported_modules']+=1;continue
        before=(result['checked'],result['unresolved'],len(result['findings']))
        try:Calls(p,m).visit(m['tree'])
        except (ValueError,TypeError,RecursionError,KeyError):
            # Never retain partial facts or count from a failing module.
            result['checked'],result['unresolved']=before[:2];del result['findings'][before[2]:]
            result['limited']=True;result['unsupported_modules']+=1
    return result

def issue_text(code):
    kind,_,name=code.partition(':')
    return {'too_many_positional':'za dużo argumentów pozycyjnych','positional_only':'argument tylko pozycyjny '+name,'duplicate':'powtórzony argument '+name,'unexpected':'nieznany argument '+name,'missing':'brakuje argumentu '+name}[kind]
