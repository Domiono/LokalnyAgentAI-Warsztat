"""Plain-language review and bounded visual form; the model has no authority."""
import json,re
import flow_graph070 as g
from personal_memory import sensitive
from project_read import scrub
def objective(s):
 if not isinstance(s,str) or not 1<=len(s.strip())<=1000 or sensitive(s) or scrub(s)!=s:raise ValueError("Podaj cel bez danych prywatnych.")
 return s.strip()
def preview(goal):
 if type(goal)is dict and goal.get("platform")=="android_records":
  import collection_form071
  return collection_form071.preview(goal)
 if type(goal)is dict and goal.get("platform")=="android":
  from program_backend071 import document_profile,merge
  if document_profile(goal) is merge:return merge.graph.description(goal)
  import document_form071
  return document_form071.preview(goal)
 g.compile_goal(goal)
 labels={n['id']:n.get('label',n['id']) for n in goal['nodes']}
 labels.update({x['ref']:x['label'] for x in goal['outputs'] if x['ref'] not in {n['id'] for n in goal['nodes'] if n['op']=='number'}})
 inputs=[n['label'] for n in goal['nodes'] if n['op']=='number'];outs=[o['label'] for o in goal['outputs']]
 if len(set(x.casefold() for x in inputs))!=len(inputs) or len(set(x.casefold() for x in outs))!=len(outs):raise ValueError("Nazwy pól i wyników muszą być jednoznaczne.")
 rows=[goal['title']]
 for n in goal['nodes']:
  t=n['op'];i=n['id'];name=labels[i]
  if t=='number':rows.append(f"{name}: {n['min']} – {n['max']}"+(" (całkowite)" if n['integer'] else ""))
  elif t=='formula':rows.append(name+" = "+re.sub(r'[a-z][a-z0-9_]*',lambda m:labels[m.group()],n['expression']))
  elif t=='compare':rows.append(name+": "+labels[n['left']]+" "+{'gte':'≥','lte':'≤','gt':'>','lt':'<','eq':'='}[n['relation']]+" "+labels[n['right']])
  else:rows.append(name+": jeśli "+labels[n['condition']]+", wtedy "+n['yes']+", inaczej "+n['no'])
 rows.append("Wyniki: "+", ".join(outs))
 return "\n".join(rows)
def manual(form):
 if type(form)is dict and form.get("profile")=="collection":
  import collection_form071
  return collection_form071.manual(form)
 if type(form)is dict and form.get("profile")=="documents":
  import document_form071
  return document_form071.manual(form)
 if not isinstance(form,dict) or set(form)!={'title','inputs','operations','outputs'}:raise ValueError("Nieprawidłowy formularz.")
 nodes=[];refs={};names={};numbers=set()
 if not 1<=len(form['inputs'])<=6 or not 1<=len(form['operations'])<=12:raise ValueError("Wybierz pola i działania.")
 for k,x in enumerate(form['inputs'],1):
  if set(x)!={'label','min','max','integer'}:raise ValueError("Pole")
  i='p'+str(k);nodes.append(dict(x,id=i,op='number'));numbers.add(i);names[i]=x['label']
 for k,x in enumerate(form['operations'],1):
  if set(x)!={'label','left','operator','right','yes','no'} or x['left'] not in numbers or x['right'] not in numbers:raise ValueError("Wybierz wcześniejsze pola liczbowe.")
  i='r'+str(k);op=x['operator'];names[i]=x['label'];a=x['left'];b=x['right']
  if op in ('+','-','*','/'):
   if x['yes'] or x['no']:raise ValueError("Wynik liczbowy nie wymaga tekstów.")
   nodes.append({'id':i,'op':'formula','expression':a+op+b});numbers.add(i)
  elif op in ('gte','lte','gt','lt','eq'):
   c='c'+str(k);nodes.extend([{'id':c,'op':'compare','left':a,'right':b,'relation':op},{'id':i,'op':'select','condition':c,'yes':x['yes'],'no':x['no']}])
  else:raise ValueError("Operacja")
 goal={'platform':'offline_browser','network':'none','title':form['title'],'nodes':nodes,'outputs':[{'ref':i,'label':names[i]} for i in form['outputs']]}
 preview(goal);return goal
def parse(raw):
 if not isinstance(raw,str) or len(raw)>10000:raise ValueError("Brak poprawnego planu.")
 def pairs(xs):
  d={}
  for k,v in xs:
   if k in d:raise ValueError("Powtórzony klucz.")
   d[k]=v
  return d
 goal=json.loads(raw,object_pairs_hook=pairs)
 if type(goal)is not dict or goal.get("platform")!="offline_browser":raise ValueError("Niepotwierdzony profil planu.")
 preview(goal);return goal
def propose(state,text):
 # Only already-running local models; no history, project data, or tool list.
 text=objective(text);model=state.agent.model
 from managed_engine import ManagedEngine
 # Managed engine might start a model implicitly: no auto-start here.
 if not hasattr(model,'is_ready') or not model.is_ready():return None
 if isinstance(model,ManagedEngine):model=model.client
 from conversation_failure070 import final_text
 prompt="Zwróć wyłącznie JSON opis programu offline: platform offline_browser, network none, title, nodes i outputs. node number: id,op,label,min,max,integer; formula: id,op,expression; compare: id,op,left,right,relation (gte,lte,gt,lt,eq); select: id,op,condition,yes,no. outputs: ref,label. Nie wymyślaj brakujących wymagań, wtedy zwróć {}. Bez plików, sieci, kodu i narzędzi."
 try:return parse(final_text(model.complete([{'role':'system','content':prompt},{'role':'user','content':text}],[])))
 except (ValueError,TypeError,KeyError,OSError,RuntimeError,RecursionError):return None
