"""Ordinary form fields -> typed generic document graph, no command templates."""
import document_graph070 as g
from program_backend071 import document_fields
OPS={'lines':(), 'filter_lines':('literal','match','case_sensitive'),
     'where':('column','literal','match','case_sensitive'), 'columns':('columns',),
     'take':('limit',),'count':(),'join':('separator',)}
def manual(form):
    if type(form)is not dict or set(form)!={'profile','title','inputs','operations','outputs'} or form['profile']!='documents':raise ValueError('Nieprawidłowy formularz dokumentów.')
    ins,ops,outs=form['inputs'],form['operations'],form['outputs']
    if type(ins)is not list or not 1<=len(ins)<=2 or type(ops)is not list or len(ins)+len(ops)>12 or type(outs)is not list or not 1<=len(outs)<=6:raise ValueError('Zakres programu dokumentów.')
    nodes=[]
    for i,x in enumerate(ins,1):
        if type(x)is not dict or set(x)!={'label','format',*(['separator'] if x.get('format')=='csv' else [])}:raise ValueError('Pole dokumentu.')
        nodes.append({'id':'f'+str(i),'op':'file',**x})
    for i,x in enumerate(ops,1):
        if type(x)is not dict or type(x.get('op'))is not str or x['op'] not in OPS or set(x)!={'op','input',*OPS[x['op']]}:raise ValueError('Krok programu.')
        nodes.append({'id':'r'+str(i),**x})
    goal={'platform':'android','network':'none','title':form['title'],'nodes':nodes,'outputs':outs}
    document_fields(goal)
    return goal
def preview(goal):
    document_fields(goal)
    labels={};rows=[goal['title'],'Android, lokalnie. Dane wybierasz dopiero w gotowej aplikacji; tutaj nie odczytuję dokumentów.']
    for n in goal['nodes']:
        k=n['op'];i=n['id']
        if k=='file':
            label=n['label'];kind={'docx':'DOCX (tylko treść)','text':'TXT','csv':'CSV'}[n['format']]
            sep={'comma':'przecinek','semicolon':'średnik','tab':'tabulator'}.get(n.get('separator'))
            rows.append('Wejście '+i+': '+label+' — '+kind+(', separator '+sep if sep else ''));labels[i]=label;continue
        src=labels[n['input']]
        if k=='lines':desc='Podziel tekst na wiersze z '+src
        elif k in ('filter_lines','where'):
            desc='Filtr '+src+(', kolumna „'+n['column']+'”' if k=='where' else '')+(' zawiera ' if n['match']=='contains' else ' równa się ')+'„'+n['literal']+'”'+(' (rozróżnia wielkość liter)' if n['case_sensitive'] else ' (bez rozróżnienia wielkości liter)')
        elif k=='columns':desc='Wybierz kolumny '+', '.join('„'+x+'”' for x in n['columns'])+' z '+src
        elif k=='take':desc='Weź pierwsze '+str(n['limit'])+' pozycji z '+src
        elif k=='count':desc='Policz pozycje z '+src
        else:desc='Połącz wiersze z '+src+(' nową linią' if n['separator']=='newline' else ' spacją')
        rows.append('Krok '+i+': '+desc);labels[i]='kroku '+i
    for o in goal['outputs']:
        rows.append('Wynik „'+o['label']+'”: '+labels[o['ref']]+ ('; osobny zapis '+o['export'].upper() if o['export']!='none' else '; tylko podgląd'))
    rows.append('Brak internetu. Eksport wyłącznie do nowego pustego pliku w Pamięci wewnętrznej, bez nadpisywania wejścia. CSV neutralizuje formuły apostrofem.')
    return '\n'.join(rows)
