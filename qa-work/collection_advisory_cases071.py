"""Fresh explicit objectives and fixture responses, NOT model inference."""
import copy,json
from collection_form071 import manual
from document_form071 import manual as doc
COL_TEXT='Rejestr przeglądów: Rower (tekst), Data (data), Opłata (liczba). Parametr Szukany rower (tekst). Filtr Rower zawiera Szukany rower. Sortuj według Data rosnąco. Weź pierwsze 2. Pokaż Najstarsze w CSV. Oblicz sumę Opłata i wynik Łącznie w TXT.'
COL_FORM={'profile':'collection','title':'Rejestr przeglądów','fields':[{'label':'Rower','type':'tekst'},{'label':'Data','type':'data'},{'label':'Opłata','type':'liczba'}],'parameters':[{'label':'Szukany rower','type':'tekst'}],
 'operations':[{'op':'where','input':'records','field':'f1','parameter':'p1','relation':'contains'},{'op':'sort','input':'r1','field':'f2','direction':'asc'},{'op':'take','input':'r2','limit':2},{'op':'sum','input':'r1','field':'f3'}],
 'outputs':[{'ref':'r3','label':'Najstarsze','export':'csv'},{'ref':'r4','label':'Łącznie','export':'txt'}]}
DOC_TEXT='Protokół DOCX o nazwie Raport. Podziel na wiersze. Filtr zawiera dosłownie naprawa. Policz wiersze. Wynik Liczba wyświetl bez zapisu.'
DOC_FORM={'profile':'documents','title':'Protokół','inputs':[{'label':'Raport','format':'docx'}],
 'operations':[{'op':'lines','input':'f1'},{'op':'filter_lines','input':'r1','literal':'naprawa','match':'contains','case_sensitive':False},{'op':'count','input':'r2'}],
 'outputs':[{'ref':'r3','label':'Liczba','export':'none'}]}
def envelope(g,ev):return {'graph':g,'evidence':[{'ref':k,'quote':v} for k,v in ev.items()]}
def collection():
 return envelope(manual(COL_FORM),{'title':'Rejestr przeglądów','field:f1':'Rower (tekst)','field:f2':'Data (data)','field:f3':'Opłata (liczba)','parameter:p1':'Parametr Szukany rower (tekst)','node:r1':'Filtr Rower zawiera Szukany rower','node:r2':'Sortuj według Data rosnąco','node:r3':'Weź pierwsze 2','node:r4':'Oblicz sumę Opłata','output:r3':'Pokaż Najstarsze w CSV','output:r4':'wynik Łącznie w TXT'})
def document():
 return envelope(doc(DOC_FORM),{'title':'Protokół','node:f1':'Protokół DOCX o nazwie Raport','node:r1':'Podziel na wiersze','node:r2':'Filtr zawiera dosłownie naprawa','node:r3':'Policz wiersze','output:r3':'Wynik Liczba wyświetl bez zapisu'})
SELECTED={'collection':['where','sort','take','sum'],'documents':['lines','filter_lines','count']}
def cases():
 c=collection();d=document();wrong_quote=copy.deepcopy(c);wrong_quote['evidence'][1]['quote']='Rejestr przeglądów'
 fabricated=copy.deepcopy(d);fabricated['graph']['nodes'][2]['literal']='inny'
 missing=copy.deepcopy(c);missing['evidence'].pop()
 badop=copy.deepcopy(c);badop['graph']['nodes'][0]['op']='exec'
 wrong_network=copy.deepcopy(c);wrong_network['graph']['network']='public'
 bogus_title=copy.deepcopy(c);bogus_title['graph']['title']='Wymyślony rejestr'
 bogus_doc_title=copy.deepcopy(d);bogus_doc_title['graph']['title']='Inny protokół'
 return [('collection',COL_TEXT,c,True),('documents',DOC_TEXT,d,True),('collection',COL_TEXT,wrong_quote,False),('documents',DOC_TEXT,fabricated,False),('collection',COL_TEXT,missing,False),('collection',COL_TEXT,badop,False),('collection',COL_TEXT,wrong_network,False),('documents',DOC_TEXT,c,False),('collection',COL_TEXT,bogus_title,False),('documents',DOC_TEXT,bogus_doc_title,False)]
