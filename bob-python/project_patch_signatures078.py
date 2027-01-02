"""Read-only bounded cross-file evidence for an existing staged Python group.
Never import/execute project code, modify proposals, write or approve a patch.
Scope: complete visible local Python inventory under exact selected root.
"""
import hashlib,os,sqlite3
from function_probe059 import safe
from project_audit052 import safe_label
from example_memory059 import checked,key,KEY
import python_signature_graph073 as graph
import snapshot070,snapshot_windows070

PARTIAL='Powiązane wywołania Python: nie potwierdziłem pełnego odczytu w bezpiecznym limicie; nie oceniam konfliktów.'
def group_snapshot(w):
    if w.pending or len(w.groups)!=1:raise RuntimeError('group changed')
    group_key,group=next(iter(w.groups.items()))
    if type(group) is not list or not 2<=len(group)<=3:raise RuntimeError('group changed')
    rows=[]
    for r in group:
        path,original,old,text,next_raw,new=(r[k] for k in ('path','original','old','text','next','new_text'))
        if not (type(path) is str and path.endswith('.py') and safe(path) and isinstance(original,bytes) and isinstance(next_raw,bytes) and type(text) is str and type(new) is str and original.decode('utf-8')==text and new.encode('utf-8')==next_raw and hashlib.sha256(original).hexdigest()==old and original!=next_raw and max(len(original),len(next_raw))<=graph.MAX_FILE):
            raise RuntimeError('group bytes changed')
        rows.append((path,original,old,text,next_raw,new))
    if len({r[0] for r in rows})!=len(rows):raise RuntimeError('duplicate group path')
    return group_key,group,tuple(rows)

def applies(w):
    # Existing group path only. Single-file and existing mixed/GDScript
    # numerical review routes retain their exact prior implementation.
    if w.pending or len(w.groups)!=1:return False
    rows=next(iter(w.groups.values()))
    return isinstance(rows,list) and bool(rows) and all(isinstance(r,dict) and isinstance(r.get('path'),str) and r['path'].endswith('.py') for r in rows)

def structural_report(paths,sources,overlay):
    after=dict(sources);after.update(overlay)
    a=graph.inspect_sources(paths,sources);b=graph.inspect_sources(paths,after)
    if a['limited'] or b['limited']:return PARTIAL
    def rows(state,label):
        out=[f"{label}: potwierdzone statyczne konflikty {len(state['findings'])}; sprawdzone wywołania {state['checked']}; pominięte/niejednoznaczne {state['unresolved']}; pliki poza zakresem {state['unsupported_modules']}."]
        for row in state['findings'][:8]:
            out.append(f"{safe_label(row['path'])}:{row['line']} → {safe_label(row['target'])}:{row['decl']} ({safe_label(row['function'])}): "+"; ".join(graph.issue_text(i) for i in row['issues'])+'.')
        if len(state['findings'])>8:out.append('Pokazuję pierwszych 8 konfliktów w tym stanie.')
        if state['checked']==0:out.append('Nie potwierdziłem żadnego obsługiwanego powiązanego wywołania w tym stanie.')
        return out
    out=['Powiązane wywołania Python (stan zapisany i propozycja w pamięci, także w niezmienianych plikach):']
    out+=rows(a,'Przed');out+=rows(b,'Po')
    if b['findings']:out.append('Propozycja nadal zawiera statyczne konflikty z widocznymi deklaracjami. Sprawdź te miejsca przed decyzją o zapisie.')
    if a['unresolved'] or b['unresolved'] or a['unsupported_modules'] or b['unsupported_modules']:out.append('Nieporównane lub dynamiczne odwołania mogą ukrywać inne problemy. Nie potwierdzam ich poprawności ani naprawienia.')
    out.append('To odrębna kontrola argumentów względem widocznych deklaracji, nie uruchomienie kodu ani dowód działania programu. Nie zmieniałem plików.')
    return '\n'.join(out)

def run(chat,number_report,*,bad,stale,partial):
    w=chat.s.w
    def identity(root):
        st=root.stat(follow_symlinks=False);return st.st_dev,st.st_ino
    def test_data():
        row=chat.db.execute('SELECT substr(value,1,32769) FROM chat_options WHERE name=?',(KEY,)).fetchone()
        return row[0] if row else '{}'
    # Capture selected root and owner before any bounded content reads.
    try:
        root=w.root
        if root.resolve(strict=True)!=root:return bad
        ident=identity(root);project=chat.project_key();gk,g,rows=group_snapshot(w)
        original={r[0]:r[1] for r in rows};overlay={r[0]:r[5] for r in rows}
        raw=test_data();data=checked(raw);inv=w.list_inventory()
        paths=set(inv['files'])
        if inv['truncated'] or len(paths)!=len(inv['files']) or not set(original)<=paths:return partial
        selected=sorted(p for p in paths if safe(p) and key(project,p) in data)
        py=sorted(p for p in paths if p.endswith('.py'))
        include_graph=len(py)<=graph.MAX_FILES and all(safe(p) for p in py)
        reading=sorted(set(selected)|set(original)|(set(py) if include_graph else set()))
        reader=snapshot_windows070.permitted if os.name=='nt' else snapshot070.permitted
        def current(*,inventory=False):
            if chat.s.w is not w or w.root!=root or root.resolve(strict=True)!=root or identity(root)!=ident or chat.project_key()!=project or test_data()!=raw:return False
            if inventory and (inv!=w.list_inventory() or root.resolve(strict=True)!=root or identity(root)!=ident):return False
            now_key,now_group,now_rows=group_snapshot(w)
            return now_key==gk and now_group is g and now_rows==rows
        if not current(inventory=True):return stale
        saved={};marks={};size=0
        for path in reading:
            if not current():return stale
            rawfile,mark=reader(root,path,limit=graph.MAX_FILE,expected_root=ident)
            size+=len(rawfile)
            if size>graph.MAX_TOTAL:return partial
            if path in original and original[path]!=rawfile:return stale
            saved[path]=rawfile;marks[path]=mark
        numbers=number_report(raw,project,{p:saved[p].decode('utf-8') for p in selected},overlay)
        evidence=PARTIAL
        if include_graph:
            sources={p:saved[p].decode('utf-8-sig') for p in py}
            evidence=structural_report(paths,sources,overlay)
        if not current(inventory=True):return stale
        for path in reading:
            if not current() or reader(root,path,limit=graph.MAX_FILE,expected_root=ident)[1]!=marks[path]:return stale
        if not current(inventory=True):return stale
        return numbers+'\n'+evidence
    except RuntimeError:return stale
    except (OSError,ValueError,TypeError,UnicodeError,KeyError,RecursionError,sqlite3.Error):return bad
