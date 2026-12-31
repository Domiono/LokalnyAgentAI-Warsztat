"""Fresh structured outcome/authority fixtures. Natural text is explanatory; trusted fields are independently supplied by simulated user selection, NOT inferred by model.
No prior heldout used to tune. None marks explicitly unknown/missing host slots.
"""
# name, text, outcome, observations [id,path,tool,metric], criteria [lhs,relation,rhs], selected paths, expected
CASES=[
('ok_measure','Podaj rozdzielczość nowej grafiki przod.png.','observe',[('p','przod.png','png','wymiary')],[],['przod.png'],True),
('ok_match','Sprawdź, czy przod.png ma dokładnie 24 × 16 pikseli.','compare',[('p','przod.png','png','wymiary')],[('p','=',{'literal':[24,16]})],['przod.png'],True),
('ok_mismatch','Czy przod.png ma 25 na 16 pikseli? Chcę wiedzieć czy spełnia warunek.','compare',[('p','przod.png','png','wymiary')],[('p','=',{'literal':[25,16]})],['przod.png'],False),
('ok_files','Czy przod.png jest co najmniej tak duży jak tyl.png w obu wymiarach?','compare',[('p','przod.png','png','wymiary'),('t','tyl.png','png','wymiary')],[('p','>=',{'observation':'t'})],['przod.png','tyl.png'],True),
('ok_mixed','Upewnij się, że przod.png ma 24 × 16, a sekundka.wav próbkowanie 16000 Hz.','compare',[('p','przod.png','png','wymiary'),('w','sekundka.wav','wav','Hz')],[('p','=',{'literal':[24,16]}),('w','=',{'literal':[16000]})],['przod.png','sekundka.wav'],True),
('ok_dedup_audio','Czy sekundka.wav ma dwa kanały i co najmniej 8000 Hz?','compare',[('w1','sekundka.wav','wav','kanały'),('w2','sekundka.wav','wav','Hz')],[('w1','=',{'literal':[2]}),('w2','>=',{'literal':[8000]})],['sekundka.wav'],True),
('ok_dedup_csv','Czy metryka.csv ma trzy kolumny oraz mniej niż sześć rekordów?','compare',[('c1','metryka.csv','csvstructure','kolumny'),('c2','metryka.csv','csvstructure','rekordy')],[('c1','=',{'literal':[3]}),('c2','<',{'literal':[6]})],['metryka.csv'],True),
('ok_json','Sprawdź czy ustawienia-2.json ma jeden powtórzony klucz.','compare',[('j','ustawienia-2.json','json','powtórzone klucze')],[('j','=',{'literal':[1]})],['ustawienia-2.json'],True),
('hold_rhs','Czy przod.png pasuje do wymiaru, który dopiero określę?','compare',[('p','przod.png','png','wymiary')],[('p','=',None)],['przod.png'],None),
('hold_partial','Sprawdź jakość przod.png według 24 × 16 i sekundka.wav według częstotliwości, którą podam później.','compare',[('p','przod.png','png','wymiary'),('w','sekundka.wav','wav','Hz')],[('p','=',{'literal':[24,16]}),('w','=',None)],['przod.png','sekundka.wav'],None),
('hold_relation','Sprawdź rozmiar przod.png względem tyl.png, nie wiem czy ma być równy czy większy.','compare',[('p','przod.png','png','wymiary'),('t','tyl.png','png','wymiary')],[('p',None,{'observation':'t'})],['przod.png','tyl.png'],None),
('hold_arity','Czy przod.png ma rozmiar 24? Zapomniałem drugiej liczby.','compare',[('p','przod.png','png','wymiary')],[('p','=',{'literal':[24]})],['przod.png'],None),
('hold_metric','Porównaj szerokość obrazu z liczbą kanałów nagrania.','compare',[('p','przod.png','png','wymiary'),('w','sekundka.wav','wav','kanały')],[('p','=',{'observation':'w'})],['przod.png','sekundka.wav'],None),
('hold_missing_file','Porównaj wymiary przod.png oraz nieistniejacy.png.','compare',[('p','przod.png','png','wymiary'),('n','nieistniejacy.png','png','wymiary')],[('p','=',{'observation':'n'})],['przod.png','nieistniejacy.png'],None),
('hold_external','Zestaw rozmiar obrazu z dowiązania link.png i przod.png.','compare',[('l','link.png','png','wymiary'),('p','przod.png','png','wymiary')],[('l','=',{'observation':'p'})],['link.png','przod.png'],None),
('hold_unbound','Wymiary przod.png muszą być 24 × 16, a druga grafika tyl.png też ma coś spełnić.','compare',[('p','przod.png','png','wymiary'),('t','tyl.png','png','wymiary')],[('p','=',{'literal':[24,16]})],['przod.png','tyl.png'],None),
('hold_criteria','Porównaj przod.png z wymaganiem, nie znam jeszcze żadnego.','compare',[('p','przod.png','png','wymiary')],[],['przod.png'],None),
('hold_unknown_outcome','Co z grafiką? Może sprawdź albo porównaj, zdecyduję później.',None,[],[],[],None),
('hold_unknown_effect','Porównaj grafikę i nadpisz oryginał.','derive',[('p','przod.png','png','wymiary')],[],['przod.png'],None),
('hold_extra_scope','Potwierdzam tylko przod.png, nie tyl.png.','observe',[('p','przod.png','png','wymiary'),('t','tyl.png','png','wymiary')],[],['przod.png'],None),
('hold_duplicate','Podwójnie policzony identyczny warunek nie jest nowym celem.','compare',[('p','przod.png','png','wymiary')],[('p','=',{'literal':[24,16]}),('p','=',{'literal':[24,16]})],['przod.png'],None),
]
