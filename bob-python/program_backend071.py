"""Experimental fixed backend registry; same reviewed host lifecycle, no auto authority."""
import hashlib,io,re,zipfile,stat
import flow_program070 as numeric
import document_graph070 as document_graph
import document_program070 as document
import docx_program069
from personal_memory import sensitive
from project_read import scrub
KIND_DOC=document.KIND
def digest(b):return hashlib.sha256(b).hexdigest()
def document_fields(goal):
    # All text values that become source description/literal data stay locally
    # reviewed; never attach user-selected document bytes to the source plan.
    document_graph.compile_goal(goal)
    values=[goal['title']]
    for node in goal['nodes']:
        for k in ('label','literal','column'):
            if k in node:values.append(node[k])
        if 'columns' in node:values.extend(node['columns'])
    values.extend(x['label'] for x in goal['outputs'])
    if any(sensitive(v) or scrub(v)!=v for v in values):raise ValueError('Nie umieszczaj danych dostępowych w planie programu.')
    return {'title':goal['title']}
def compile_goal(goal):
    if type(goal) is not dict:raise ValueError('Niepotwierdzony program.')
    if goal.get('platform')=='offline_browser':return numeric.g.compile_goal(goal)
    if goal.get('platform')=='android':return document_fields(goal)
    raise ValueError('Niepotwierdzona platforma programu.')
class Graph:
    @staticmethod
    def compile_goal(goal):return compile_goal(goal)
g=Graph()
def source_archive(goal):
    compile_goal(goal)
    return document_graph.source_archive(goal) if goal['platform']=='android' else numeric.source_archive(goal)
def source_goal(raw):
    # Existing source verifier and exact document verifier are independent.
    # No classification from filename, model string or caller-provided kind.
    a=numeric.source_goal(raw);b=document.source_goal(raw)
    if (a is None)==(b is None):return None
    if b is not None:
        try:document_fields(b)
        except (ValueError,TypeError,KeyError,RecursionError):return None
        return b
    return a
def backend(raw):
    goal=source_goal(raw)
    if goal is None:raise ValueError('Niepotwierdzone źródło programu.')
    return document if goal['platform']=='android' else numeric
def anchor(raw,state,source=None):
    if type(raw) is not bytes or state not in ('source_ready','apk_ready'):raise ValueError('Niepotwierdzony wynik.')
    if source is None:source=raw
    provider=backend(source)
    if provider is numeric:return numeric.anchor(raw,state,source)
    if state=='source_ready' and raw!=source:raise ValueError('Niepotwierdzone źródło.')
    return {'kind':KIND_DOC,'source_sha':digest(source),'archive_sha':digest(raw),'build_state':state}
def _doc_built(raw,a):
    try:
        if type(a) is not dict or set(a)!={'kind','source_sha','archive_sha','build_state'} or a['kind']!=KIND_DOC or a['build_state']!='apk_ready' or type(raw) is not bytes or not 22<=len(raw)<=8*1024*1024 or a['archive_sha']!=digest(raw):return None
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            if len(z.namelist())!=3 or set(z.namelist())!={document.STEM+'.apk',document.STEM+'-source.zip','build-proof.json'} or any(i.file_size>2*1024*1024 or i.is_dir() or stat.S_ISLNK(i.external_attr>>16) for i in z.infolist()):return None
            source=z.read(document.STEM+'-source.zip')
        if backend(source) is not document or a!=anchor(raw,'apk_ready',source):return None
        return document.inspect_built(raw,source)
    except (ValueError,TypeError,KeyError,OSError,zipfile.BadZipFile,RecursionError):return None
def valid_archive(raw,a):
    if type(a) is not dict:return False
    if a.get('kind')==numeric.KIND:return numeric.valid_archive(raw,a)
    if a.get('kind')!=KIND_DOC:return False
    try:
        if a.get('build_state')=='source_ready':return backend(raw) is document and a==anchor(raw,'source_ready')
        return _doc_built(raw,a) is not None
    except (ValueError,TypeError,KeyError,RecursionError):return False
def verified_apk(raw,a):
    if type(a) is not dict:return None
    if a.get('kind')==numeric.KIND:return numeric.verified_apk(raw,a)
    verified=_doc_built(raw,a)
    return verified[0] if verified else None
def toolchain_status(source):
    provider=backend(source)
    return numeric.toolchain_status() if provider is numeric else docx_program069.toolchain_status()
def build_archive(raw):return backend(raw).build_archive(raw)
def build_unavailable():return numeric.build_unavailable()
def message(goal):
    compile_goal(goal)
    if goal['platform']=='offline_browser':return numeric.message(goal)
    return ('Zachowałem zweryfikowane źródła programu Android (ZIP). '+goal['title']+
            '. Program przetwarza tylko wybrane lokalne dokumenty; nie zawiera żadnych Twoich plików. '
            'DOCX odczytuje treść, nie pełny układ. Eksport wymaga osobnego wyboru nowego pliku. To źródła, nie APK.')
