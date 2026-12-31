"""HOLD: host-approved read-only syntax navigation, not a semantic call graph."""
import ast, hashlib, os, re, time
from pathlib import Path, PurePosixPath
from project_audit052 import safe_label
from project_import_audit065 import resolve
from project_read import scrub
from snapshot070 import permitted as posix_read
from snapshot_windows070 import permitted as win_read

EXT={'.py':'python','.gd':'gdscript','.kt':'kotlin','.cpp':'cpp','.h':'cpp','.c':'cpp'}
ID=r'[A-Za-z_][A-Za-z_0-9]{0,79}'
QID=re.compile(ID+r'(?:(?:\.|::)'+ID+r')*')
PATH=re.compile(r'[A-Za-z0-9_][A-Za-z0-9_./-]{0,159}')
MAX_FILES,MAX_FILE,MAX_TOTAL,MAX_NODES,MAX_FACTS=100,80000,2000000,50000,12000
class Hold(ValueError): pass
def valid_name(s):return isinstance(s,str) and len(s)<=160 and QID.fullmatch(s) is not None
def valid_path(s):return isinstance(s,str) and PATH.fullmatch(s) is not None and all(x not in ('','.','..') for x in s.split('/'))
def leaf(s):return re.split(r'\.|::',s)[-1]
def ident(n):
    if isinstance(n,ast.Name):return n.id
    if isinstance(n,ast.Attribute):
        a=ident(n.value)
        return a+'.'+n.attr if a else n.attr
    return None

class Extractor:
    def __init__(self,path,raw,deadline):
        self.path,self.raw,self.deadline=path,raw,deadline
        self.lang=EXT[PurePosixPath(path).suffix.lower()]
        self.facts=[];self.nodes=0
        self.src=raw.decode('utf-8-sig')
        if '\x00' in self.src or '-----BEGIN ' in self.src and 'PRIVATE KEY-----' in self.src:raise Hold('source unavailable')
        if len(self.src.splitlines())>5000:raise Hold('line cap')
        self.lines=self.src.splitlines()
    def tick(self):
        self.nodes+=1
        if self.nodes>MAX_NODES or len(self.facts)>=MAX_FACTS or time.monotonic()>self.deadline:raise Hold('syntax budget')
    def add(self,kind,name,line,**kw):
        if not (1<=line<=len(self.lines)):return
        if scrub(self.lines[line-1])!=self.lines[line-1]:return
        if not (valid_name(name) or kind=='dependency' and (valid_path(name) or name.startswith('.') and valid_name(name.lstrip('.')))):return
        if any(not isinstance(v,str) or len(v)>160 for v in kw.values()):return
        self.facts.append(dict(kind=kind,name=name,line=line,path=self.path,language=self.lang,**kw))
    def python(self):
        try:t=ast.parse(self.src)
        except (SyntaxError,RecursionError):raise Hold('Python syntax')
        stack=[(t,())]
        while stack:
            n,scope=stack.pop();self.tick()
            sub=scope
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                q='.'.join((*scope,n.name));self.add('definition',q,n.lineno);sub=(*scope,n.name)
            elif isinstance(n,ast.Call):
                q=ident(n.func)
                if q:self.add('call',q,n.lineno)
            elif isinstance(n,ast.Import):
                for a in n.names:
                    if valid_name(a.name):
                        self.add('dependency',a.name,n.lineno,module=a.name,alias=a.asname or a.name.split('.')[0])
            elif isinstance(n,ast.ImportFrom):
                m='.'*n.level+(n.module or '')
                for a in n.names:
                    if valid_name(a.name) and (valid_name(m.lstrip('.')) or m and not m.strip('.')):
                        self.add('dependency',m if m.strip('.') else a.name,n.lineno,module=m,imported=a.name,alias=a.asname or a.name)
            for c in ast.iter_child_nodes(n):stack.append((c,sub))
    def ts(self,parsers):
        p=parsers[self.lang];raw=self.src.encode('utf-8')
        remaining=max(1,int((self.deadline-time.monotonic())*1e6))
        p.timeout_micros=min(500000,remaining)
        t=p.parse(raw)
        if t is None or t.root_node.has_error:raise Hold('syntax incomplete')
        def text(n):return raw[n.start_byte:n.end_byte].decode('utf-8') if n else ''
        def field(n,name):return n.child_by_field_name(name)
        def first(n):return n.named_child(0) if n.named_child_count else None
        def name(n):
            return text(n) if n and valid_name(text(n)) else ''
        def callname(n):
            if not n:return ''
            q=name(n)
            if q:return q
            if n.type in ('field_expression','navigation_expression'):
                return name(n.named_child(n.named_child_count-1))
            return ''
        package=''
        if self.lang=='kotlin':
            packages=[text(first(n)) for n in t.root_node.named_children if n.type=='package_header']
            if len(packages)>1:raise Hold('package ambiguous')
            if packages and valid_name(packages[0]):package=packages[0]
        stack=[(t.root_node,())]
        while stack:
            n,scope=stack.pop();self.tick();sub=scope
            k=n.type;l=n.start_point.row+1
            if self.lang=='cpp':
                if k in ('namespace_definition','class_specifier','struct_specifier'):
                    q=name(field(n,'name'))
                    if q:sub=(*scope,q)
                    if q and k!='namespace_definition':self.add('definition','::'.join(sub),l)
                elif k=='function_definition':
                    d=field(n,'declarator')
                    for _ in range(8):
                        if d is None or d.type=='function_declarator':break
                        d=field(d,'declarator')
                    q=name(field(d,'declarator')) if d is not None and d.type=='function_declarator' else ''
                    if q:self.add('definition','::'.join((*scope,q)),l)
                elif k=='call_expression':
                    q=callname(field(n,'function'))
                    if q:self.add('call',q,l)
                elif k=='preproc_include':
                    d=field(n,'path')
                    if d and d.type=='string_literal':
                        q=text(first(d))
                        if valid_path(q):self.add('dependency',q,l,include=q)
            elif self.lang=='kotlin':
                if k in ('function_declaration','class_declaration','object_declaration'):
                    q=name(field(n,'name'))
                    if q:
                        sub=(*scope,q)
                        self.add('definition','.'.join(x for x in (package,*sub) if x),l)
                elif k=='call_expression':
                    q=callname(first(n))
                    if q:self.add('call',q,l)
                elif k=='import':
                    q=name(first(n))
                    alias=name(n.named_child(1)) if n.named_child_count==2 else leaf(q)
                    if q and alias and '*' not in text(n):self.add('dependency',q,l,alias=alias)
            else:
                if k in ('function_definition','class_definition','class_name_statement'):
                    q=name(field(n,'name'))
                    if q:
                        sub=(*scope,q)
                        self.add('definition','.'.join(sub),l)
                elif k in ('call','attribute_call'):
                    q=name(first(n))
                    if q:self.add('call',q,l)
                    # literal resource dependency; do not treat dynamic paths as resolved.
                    args=field(n,'arguments')
                    a=first(args) if args else None
                    if q in ('preload','load') and a and a.type=='string':
                        m=re.fullmatch(r'["\x27]res://([^"\x27\\]+)["\x27]',text(a))
                        if m and valid_path(m[1]):self.add('dependency',m[1],l,resource=m[1])
                elif k=='extends_statement':
                    m=re.fullmatch(r'extends\s+["\x27]res://([^"\x27\\]+)["\x27]',text(n))
                    if m and valid_path(m[1]):self.add('dependency',m[1],l,resource=m[1])
            for c in reversed(n.named_children):stack.append((c,sub))
    def run(self,parsers):
        if self.lang=='python':self.python()
        else:self.ts(parsers)
        return self.facts

def load_parsers(languages=None):
    import importlib
    requested=set(languages or ('cpp','kotlin','gdscript'))-{'python'}
    if not requested:return {}
    from tree_sitter import Parser,Language
    try:return {k:Parser(Language(importlib.import_module('tree_sitter_'+k).language())) for k in sorted(requested)}
    except ImportError as exc:raise Hold('parser unavailable') from exc

def build(work,*,checkpoint=lambda phase:None,seconds=12):
    """Caller owns selected workspace. Re-read all indexed bytes before return.
    No name-derived file open, no compiler/preprocessor/import, no persistent cache.
    """
    deadline=time.monotonic()+min(seconds,15);root=Path(work.root)
    st=root.stat();root_id=(st.st_dev,st.st_ino)
    listing=work.list_inventory()
    files=sorted(p for p in listing['files'] if PurePosixPath(p).suffix.lower() in EXT)
    if listing['truncated'] or not files or len(files)>MAX_FILES or len(set(files))!=len(files):raise Hold('inventory incomplete')
    # Never silently classify a known unsupported filename as absent.
    if not all(valid_path(p) for p in files):raise Hold('path unsupported')
    read=win_read if os.name=='nt' else posix_read;parsers=load_parsers({EXT[PurePosixPath(p).suffix.lower()] for p in files})
    facts=[];marks={};total=0
    def scope():
        now=Path(work.root).stat()
        if (now.st_dev,now.st_ino)!=root_id or Path(work.root)!=root or listing!=work.list_inventory():raise Hold('scope changed')
    for path in files:
        if time.monotonic()>deadline:raise Hold('deadline')
        work.path(path) # existing Bob authorization first; handle revalidates exact path.
        raw,digest=read(root,path,MAX_FILE);total+=len(raw)
        if total>MAX_TOTAL:raise Hold('byte cap')
        marks[path]=digest
        facts.extend(Extractor(path,raw,deadline).run(parsers))
        if len(facts)>MAX_FACTS:raise Hold('fact cap')
    checkpoint('parsed');scope()
    for path in files:
        if time.monotonic()>deadline:raise Hold('deadline')
        work.path(path)
        _,digest=read(root,path,MAX_FILE)
        if digest!=marks[path]:raise Hold('source changed')
    scope()
    # Syntax facts only, never authoritative bindings/call graph. local dependency
    # candidates derive from exact inventory and actual import/include syntax.
    defs=[f for f in facts if f['kind']=='definition']
    for f in facts:
        if f['kind']!='dependency':continue
        targets=[]
        if 'resource' in f:
            if f['resource'] in marks:targets=[f['resource']]
        elif 'include' in f:
            # no compile flags/include search path, so these are candidates only.
            local=str(PurePosixPath(f['path']).parent/f['include'])
            targets=sorted({p for p in (local,f['include']) if p in marks})
        elif f['language']=='python':
            state,path=resolve(set(files),f['path'],f['module'])
            if state=='found' and path in marks:targets=[path]
            if state=='ambiguous':f['resolution']='ambiguous'
        elif f['language']=='kotlin':
            targets=sorted({d['path'] for d in defs if d['language']=='kotlin' and d['name']==f['name']})
        f['targets']=targets
        f.setdefault('resolution','syntax_candidate' if len(targets)==1 else 'ambiguous' if targets else 'unknown')
    for f in facts:f['sha256']=marks[f['path']]
    return {'facts':sorted(facts,key=lambda f:(f['path'],f['line'],f['kind'],f['name'])),'files':marks,'bytes':total,'root':str(root),'root_identity':root_id}

def lookup(index,query,language=None,limit=60):
    # Internal pure snapshot query only. Host must expose fresh_lookup, never this cache.
    if not valid_name(query) or language not in (None,*EXT.values()) or type(limit) is not int or not 1<=limit<=100:raise Hold('query')
    q=[f for f in index['facts'] if (language is None or f['language']==language) and
       (f['name']==query or leaf(f['name'])==query or f.get('alias')==query or f.get('imported')==query)]
    # name/arity/receiver typing may be dynamic; don't infer unique binding.
    definitions=sum(f['kind']=='definition' for f in q)
    return dict(status='ambiguous' if definitions>1 else 'syntax_candidates' if q else 'no_indexed_candidate',
                facts=q[:limit],total=len(q),truncated=len(q)>limit,semantic_resolution=False)

def fresh_lookup(work,query,language=None,limit=60):
    """Host-visible operation always obtains fresh verified snapshot."""
    if not valid_name(query) or language not in (None,*EXT.values()) or type(limit) is not int or not 1<=limit<=100:raise Hold("query")
    return lookup(build(work),query,language,limit)
