"""Experimental fixed backend registry; same reviewed host lifecycle, no auto authority."""
import hashlib,io,re,zipfile,stat,zlib
import flow_program070 as numeric
import document_graph070 as document_graph
import document_program070 as document
import document_merge_source078 as merge
import document_merge078 as merge_graph
import docx_program069
import collection_graph071 as collection_graph
import collection_program071 as collection
import computed_record075 as computed_graph
import computed_record_program075 as computed
from personal_memory import sensitive
from project_read import scrub
KIND_DOC=document.KIND
def digest(b):return hashlib.sha256(b).hexdigest()
def document_profile(goal):
    ns=goal.get('nodes')
    return merge if type(ns)is list and any(type(n)is dict and n.get('op')=='merge_equal' for n in ns) else document
def document_fields(goal):
    # All text values that become source description/literal data stay locally
    # reviewed; never attach user-selected document bytes to the source plan.
    profile=document_profile(goal)
    (merge_graph if profile is merge else document_graph).compile_goal(goal)
    values=[goal['title']]
    for node in goal['nodes']:
        for k in ('label','literal','column'):
            if k in node:values.append(node[k])
        if 'columns' in node:values.extend(node['columns'])
        if profile is merge and node['op']=='merge_equal':
            values.extend((node['left_key'],node['right_key'],*node['left_columns'],*node['right_columns']))
    values.extend(x['label'] for x in goal['outputs'])
    if any(sensitive(v) or scrub(v)!=v for v in values):raise ValueError('Nie umieszczaj danych dostępowych w planie programu.')
    return {'title':goal['title']}
def compile_goal(goal):
    if type(goal) is not dict:raise ValueError('Niepotwierdzony program.')
    if goal.get('platform')=='offline_browser':return numeric.g.compile_goal(goal)
    if goal.get('platform')=='android':return document_fields(goal)
    if goal.get('platform')=='android_records':
        (computed_graph.compile_goal if 'computed' in goal else collection_graph.compile_goal)(goal);return {'title':goal['title']}
    raise ValueError('Niepotwierdzona platforma programu.')
class Graph:
    @staticmethod
    def compile_goal(goal):return compile_goal(goal)
g=Graph()
def source_archive(goal):
    compile_goal(goal)
    if goal['platform']=='android_records':return (computed if 'computed' in goal else collection).source_archive(goal)
    if goal['platform']=='android':return merge.source_archive(goal) if document_profile(goal) is merge else document_graph.source_archive(goal)
    return numeric.source_archive(goal)
def source_goal(raw):
    # Every provider proves exact generated member contents independently.
    try:
        results=[(provider,provider.source_goal(raw)) for provider in (numeric,document,collection,computed,merge)]
        matches=[(provider,goal) for provider,goal in results if goal is not None]
        if len(matches)!=1:return None
        provider,goal=matches[0]
        if provider in (document,merge):
            if document_profile(goal) is not provider:return None
            document_fields(goal)
        if provider is collection:collection_graph.compile_goal(goal)
        if provider is computed:computed_graph.compile_goal(goal)
        return goal
    except (ValueError,TypeError,KeyError,OSError,RuntimeError,zipfile.BadZipFile,zlib.error,RecursionError):return None
def backend(raw):
    goal=source_goal(raw)
    if goal is None:raise ValueError('Niepotwierdzone źródło programu.')
    if goal['platform']=='android_records' and 'computed' in goal:return computed
    if goal['platform']=='android':return document_profile(goal)
    return {'android_records':collection,'offline_browser':numeric}[goal['platform']]
def anchor(raw,state,source=None):
    if type(raw) is not bytes or state not in ('source_ready','apk_ready'):raise ValueError('Niepotwierdzony wynik.')
    if source is None:source=raw
    provider=backend(source)
    if provider is numeric:return numeric.anchor(raw,state,source)
    if provider is merge and state!='source_ready':raise ValueError('Niezweryfikowany APK.')
    if state=='source_ready' and raw!=source:raise ValueError('Niepotwierdzone źródło.')
    return {'kind':provider.KIND,'source_sha':digest(source),'archive_sha':digest(raw),'build_state':state}
def _fixed_built(raw,a):
    try:
        if type(a) is not dict or set(a)!={'kind','source_sha','archive_sha','build_state'} or a['kind'] not in (document.KIND,collection.KIND,computed.KIND) or a['build_state']!='apk_ready' or type(raw) is not bytes or not 22<=len(raw)<=8*1024*1024 or a['archive_sha']!=digest(raw):return None
        provider={document.KIND:document,collection.KIND:collection,computed.KIND:computed}[a['kind']]
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            if len(z.namelist())!=3 or set(z.namelist())!={provider.STEM+'.apk',provider.STEM+'-source.zip','build-proof.json'} or any(i.file_size>2*1024*1024 or i.is_dir() or stat.S_ISLNK(i.external_attr>>16) for i in z.infolist()):return None
            source=z.read(provider.STEM+'-source.zip')
        if backend(source) is not provider or a!=anchor(raw,'apk_ready',source):return None
        return provider.inspect_built(raw,source)
    except (ValueError,TypeError,KeyError,OSError,RuntimeError,zipfile.BadZipFile,zlib.error,RecursionError):return None
def valid_archive(raw,a):
    if type(a) is not dict:return False
    if a.get('kind')==numeric.KIND:return numeric.valid_archive(raw,a)
    if a.get('kind')==merge.KIND:
        try:return a.get('build_state')=='source_ready' and a==anchor(raw,'source_ready')
        except (ValueError,TypeError,KeyError,RecursionError):return False
    if a.get('kind') not in (document.KIND,collection.KIND,computed.KIND):return False
    try:
        if a.get('build_state')=='source_ready':return a==anchor(raw,'source_ready')
        return _fixed_built(raw,a) is not None
    except (ValueError,TypeError,KeyError,RecursionError):return False
def verified_apk(raw,a):
    if type(a) is not dict:return None
    if a.get('kind')==numeric.KIND:return numeric.verified_apk(raw,a)
    verified=_fixed_built(raw,a)
    return verified[0] if verified else None
def toolchain_status(source):
    provider=backend(source)
    if provider is merge:return False
    return numeric.toolchain_status() if provider is numeric else docx_program069.toolchain_status()
def build_archive(raw):return backend(raw).build_archive(raw)
def build_unavailable():return numeric.build_unavailable()
def message(goal):
    compile_goal(goal)
    if goal['platform']=='offline_browser':return numeric.message(goal)
    if goal['platform']=='android_records' and 'computed' in goal:return ('Zachowałem zweryfikowane źródła programu Android (ZIP). '+goal['title']+'. Lokalne wpisy, pola wyliczane, filtry i wyniki; eksport osobnym wyborem. To źródła, nie APK.')
    if goal['platform']=='android_records':return ('Zachowałem zweryfikowane źródła programu Android (ZIP). '+goal['title']+'. Lokalne dopisywanie wpisów, wybrane filtry, widoki i wyniki; eksport osobnym wyborem. To źródła, nie APK.')
    if document_profile(goal) is merge:return ('Zachowałem zweryfikowane źródła programu Android (ZIP). '+goal['title']+'. Dokładne połączenie dwóch lokalnych CSV według unikalnych kluczy; niezgodność wstrzymuje wynik. To źródła, nie APK.')
    return ('Zachowałem zweryfikowane źródła programu Android (ZIP). '+goal['title']+
            '. Program przetwarza tylko wybrane lokalne dokumenty; nie zawiera żadnych Twoich plików. '
            'DOCX odczytuje treść, nie pełny układ. Eksport wymaga osobnego wyboru nowego pliku. To źródła, nie APK.')
