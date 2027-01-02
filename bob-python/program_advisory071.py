"""Model-optional, explicitly profile-scoped advisory graph. Exact quotes are evidence pointers, not semantic proof."""
import json,re
import program_backend071 as backend
PROFILES={
 'documents':{'platform':'android','label':'Dokumenty lokalne','schema':'graph: platform android, network none, title, nodes, outputs. node file: id,op,label,format (docx,text,csv), separator (comma,semicolon,tab; CSV only). lines/count: id,op,input. filter_lines: id,op,input,literal,match (contains,equals),case_sensitive boolean. where: same plus column. columns: id,op,input,columns string array. take: id,op,input,limit integer 1..1000. join: id,op,input,separator (newline,space). outputs: ref,label,export (none,txt,csv by type). 1..2 file nodes, at most 12 nodes, 6 outputs.'},
 'collection':{'platform':'android_records','label':'Rejestr wpisów i widoki','schema':'graph: platform android_records, network none,title,fields,parameters,nodes,outputs. fields and parameters: id,label,type (tekst,liczba,data). 1..8 fields,0..6 parameters. records is the stored table root. node where: id,op,input,field,parameter,relation (eq,contains for text; eq,gt,gte,lt,lte for number/date). sort: id,op,input,field,direction (asc,desc). columns: id,op,input,fields ID array. take: id,op,input,limit integer 1..1000. count: id,op,input. sum: id,op,input,field numeric. outputs: ref,label,export (none,csv tables,txt scalar). 1..12 nodes, 1..6 outputs; append records only, no edit/delete/import.'}
}
OPERATIONS={'documents':('lines','filter_lines','where','columns','take','count','join'),'collection':('where','sort','columns','take','count','sum')}
def selected_operations(profile,operations):
    if profile not in OPERATIONS or type(operations)is not list or not 1<=len(operations)<=len(OPERATIONS[profile]) or any(type(x)is not str or x not in OPERATIONS[profile] for x in operations) or len(set(operations))!=len(operations):raise ValueError('Wybierz zakres działań programu.')
    return tuple(sorted(operations))
def refs(g):
    ids={'title'}
    for n in g['nodes']:ids.add('node:'+n['id'])
    for n in g.get('fields',[]):ids.add('field:'+n['id'])
    for n in g.get('parameters',[]):ids.add('parameter:'+n['id'])
    for n in g['outputs']:ids.add('output:'+n['ref'])
    return ids
def prompt(profile,operations):
    p=PROFILES[profile];selected=selected_operations(profile,operations)
    return ('Zwróć wyłącznie JSON {"graph": <graf>, "evidence": [{"ref":"title","quote":"dokładny fragment celu"}, ...]}. '
            'Każdy tytuł, węzeł, pole, parametr i wynik musi mieć wskazany dokładny fragment celu i odpowiednio ref title, node:ID, field:ID, parameter:ID, output:REF. '
            'Nazwy pól, parametrów, wejść i wyników, format dokumentu, pola/parametry używane w kroku, dosłowny filtr, nazwy kolumn oraz cyfrowy limit muszą być jawnie zapisane w odpowiadającym fragmencie celu. Tylko jawnie wybrany profil. Nie wymyślaj brakujących wymagań, danych, limitów ani formatu. Jeżeli nie umiesz wyrazić całego celu w dozwolonej strukturze, zwróć {}. '
            'Użytkownik jawnie wybrał dokładnie działania: '+', '.join(selected)+'. Nie dodawaj ani nie pomijaj żadnego typu działania. To tylko propozycja do oceny użytkownika. Bez kodu, plików, sieci, instalacji i narzędzi. '+p['schema'])
def _pairs(xs):
    d={}
    for k,v in xs:
        if k in d:raise ValueError('Powtórzony klucz.')
        d[k]=v
    return d
def final_advisory_payload(reply):
    """Only this no-tools advisory accepts the equivalent direct final arguments.
    No repair of unknown keys, commands, spelling, types, quoted evidence, or intent.
    Both representations go through the same independent graph validator.
    """
    if type(reply) is not dict or type(reply.get('content')) is not str or reply.get('role','assistant')!='assistant':raise ValueError('Niepotwierdzona odpowiedź modelu.')
    if reply.get('tool_calls') not in (None,[]) or reply.get('function_call') is not None:raise ValueError('Niepotwierdzona odpowiedź modelu.')
    raw=reply['content']
    if not 1<=len(raw)<=48000 or len(raw.encode('utf-8','strict'))>64000:raise ValueError('Niepotwierdzona odpowiedź modelu.')
    outer=json.loads(raw,object_pairs_hook=_pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('number')))
    if type(outer)is not dict or set(outer)!={'name','arguments'} or outer['name']!='final' or type(outer['arguments'])is not dict:raise ValueError('Niepotwierdzona odpowiedź modelu.')
    args=outer['arguments']
    if set(args)=={'text'} and type(args['text'])is str:payload=args['text']
    elif set(args)=={'graph','evidence'} and reply.get('role')=='assistant':payload=json.dumps(args,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    else:raise ValueError('Niepotwierdzona odpowiedź modelu.')
    # Preserve the old final_text limit; direct JSON gains no larger budget.
    if not payload.strip() or len(payload)>8000 or len(payload.encode('utf-8','strict'))>32000:raise ValueError('Niepotwierdzona odpowiedź modelu.')
    return payload
def validate(raw,profile,objective,operations):
    selected=selected_operations(profile,operations)
    if profile not in PROFILES or type(raw)is not str or len(raw)>16000 or len(raw.encode())>24000 or type(objective)is not str or not 1<=len(objective)<=1000:raise ValueError('Niepotwierdzona propozycja.')
    import program_advice070 as advice
    if advice.objective(objective)!=objective:raise ValueError('Niepotwierdzony cel.')
    v=json.loads(raw,object_pairs_hook=_pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('number')))
    if type(v)is not dict or set(v)!={'graph','evidence'} or type(v['graph']) is not dict or v['graph'].get('platform')!=PROFILES[profile]['platform']:raise ValueError('Niepotwierdzony profil planu.')
    graph=v['graph']
    if 'computed' in graph:raise ValueError('Pola wyliczane wymagają jawnego formularza użytkownika.')
    backend.compile_goal(graph);advice.preview(graph)
    if tuple(sorted({n['op'] for n in graph['nodes'] if n['op']!='file'}))!=selected:raise ValueError('Plan nie odpowiada wybranym działaniom.')
    expected=refs(graph);seen={};ev=v['evidence']
    if type(ev)is not list or len(ev)!=len(expected):raise ValueError('Brak kompletnych odniesień do celu.')
    for e in ev:
        if type(e)is not dict or set(e)!={'ref','quote'} or type(e['ref']) is not str or e['ref'] not in expected or e['ref'] in seen or type(e['quote']) is not str or not 3<=len(e['quote'])<=180 or e['quote'].strip()!=e['quote'] or e['quote'] not in objective:raise ValueError('Niepotwierdzony fragment celu.')
        seen[e['ref']]=e['quote']
    # Do not let an unrelated exact quote launder an invented named requirement.
    # Require explicit labels, filter literal/column and numeric take bounds from
    # their own quoted source span. Unclear inflections/unnamed fields HOLD.
    def anchored(ref,value,exact=False):
        q=seen[ref]
        if (value not in q if exact else value.casefold() not in q.casefold()):raise ValueError('Wymaganie nie występuje w przytoczonym fragmencie.')
    anchored('title',graph['title'])
    for f in graph.get('fields',[]):anchored('field:'+f['id'],f['label'])
    for f in graph.get('parameters',[]):anchored('parameter:'+f['id'],f['label'])
    field_labels={f['id']:f['label'] for f in graph.get('fields',[])};param_labels={f['id']:f['label'] for f in graph.get('parameters',[])}
    for n in graph['nodes']:
        ref='node:'+n['id']
        if n['op']=='file':
            anchored(ref,n['label']);anchored(ref,{'docx':'DOCX','text':'TXT','csv':'CSV'}[n['format']])
        if 'field' in n:anchored(ref,field_labels[n['field']])
        if 'parameter' in n:anchored(ref,param_labels[n['parameter']])
        for k in n.get('fields',[]):anchored(ref,field_labels[k])
        if 'literal' in n:anchored(ref,n['literal'],True)
        if 'column' in n:anchored(ref,n['column'])
        for col in n.get('columns',[]):anchored(ref,col)
        if n['op']=='take' and not re.search(r'(?<![0-9])'+str(n['limit'])+r'(?![0-9])',seen[ref]):raise ValueError('Niepotwierdzony limit.')
    for o in graph['outputs']:
        ref='output:'+o['ref'];anchored(ref,o['label'])
        if o['export']!='none':anchored(ref,o['export'].upper())
    for f in graph.get('fields',[]):anchored('field:'+f['id'],f['type'])
    for f in graph.get('parameters',[]):anchored('parameter:'+f['id'],f['type'])
    # These are only exact text anchors. They do not prove semantic equivalence.
    review='Model zaproponował plan. Fragmenty celu są prawdziwe, ale nie dowodzą poprawności zamiaru. Sprawdź każdy krok; możesz odrzucić plan.\n'+'\n'.join(k+': „'+seen[k]+'”' for k in sorted(seen))
    return graph,review
def propose(state,profile,text,operations):
    selected_operations(profile,operations)
    if profile not in PROFILES:raise ValueError('Niepotwierdzony profil.')
    import program_advice070 as advice
    text=advice.objective(text);model=state.agent.model
    from managed_engine import ManagedEngine
    from turn_ceiling071 import scope,Mode
    # Explicit offline program advisory never inherits standard external transport.
    # The existing local model binds its exact endpoint inside this scope.
    with scope(Mode.LOCAL_ONLY):
        try:
            if isinstance(model,ManagedEngine):model=model.warm_advisory_client071()
            elif not hasattr(model,'is_ready') or not model.is_ready():return None
            if model is None:return None
            return validate(final_advisory_payload(model.complete([{'role':'system','content':prompt(profile,operations)},{'role':'user','content':text}],[])),profile,text,operations)
        except (ValueError,TypeError,KeyError,OSError,RuntimeError,RecursionError):return None
