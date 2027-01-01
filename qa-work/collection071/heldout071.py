"""Six unrepeated natural requests, three independently specified safe collection plans."""
def field(i,l,t):return {'id':i,'label':l,'type':t}
def step(i,op,source,**args):return {'id':i,'op':op,'input':source,**args}
def out(ref,label,export='none'):return {'ref':ref,'label':label,'export':export}
def goal(title,fields,params,nodes,outputs):return {'platform':'android_records','network':'none','title':title,'fields':fields,'parameters':params,'nodes':nodes,'outputs':outputs}
CASES=[
('Stwórz mi aplikację na Androida do spisywania wypożyczeń, wyszukiwania po nazwie sprzętu i sumowania kaucji.',
 goal('Rejestr sprzętu',[field('name','Sprzęt','tekst'),field('day','Data','data'),field('deposit','Kaucja','liczba')],[field('search','Szukana nazwa','tekst')],
  [step('filtered','where','records',field='name',parameter='search',relation='contains'),step('selected','columns','filtered',fields=['name','deposit']),step('total','sum','filtered',field='deposit')],[out('selected','Wyniki','csv'),out('total','Suma kaucji','txt')]),
 [['Wiertarka A','2026-01-03','10.20'],['Piła','2026-01-02','7'],['wiertarka B','2026-01-04','0.30'],['=Wiertarka','2026-01-04','2.50']],{'search':'WIERTARKA'},
 ['Liczba pozycji: 3\nSprzęt | Kaucja\nWiertarka A | 10.20\nwiertarka B | 0.30\n=Wiertarka | 2.50','13'],
 ['\ufeff"Sprzęt";"Kaucja"\r\n"Wiertarka A";"10.20"\r\n"wiertarka B";"0.30"\r\n"\'=Wiertarka";"2.50"\r\n','13']),
('Zrób mi program na Androida do ewidencji zbiorów, wybierania owoców z konkretnej działki i liczenia kilogramów.',
 goal('Zbiory ogrodowe',[field('plot','Działka','tekst'),field('fruit','Owoc','tekst'),field('kg','Kilogramy','liczba')],[field('plot_filter','Wybrana działka','tekst'),field('fruit_filter','Wybrany owoc','tekst')],
  [step('onplot','where','records',field='plot',parameter='plot_filter',relation='eq'),step('onfruit','where','onplot',field='fruit',parameter='fruit_filter',relation='eq'),step('total','sum','onfruit',field='kg'),step('number','count','onfruit')],[out('total','Razem kilogramy','txt'),out('number','Liczba zbiorów')]),
 [['A','Gruszka','0.10'],['A','Jabłko','10'],['B','Gruszka','8'],['A','Gruszka','0.20']],{'plot_filter':'A','fruit_filter':'Gruszka'},['0.3','2'],['0.3',None]),
('Napisz mi aplikację na Androida do zapisywania usterek i pokazywania najstarszych otwartych spraw.',
 goal('Rejestr usterek',[field('issue','Usterka','tekst'),field('day','Data zgłoszenia','data'),field('status','Stan','tekst')],[field('state','Filtr stanu','tekst')],
  [step('active','where','records',field='status',parameter='state',relation='eq'),step('ordered','sort','active',field='day',direction='asc'),step('first','take','ordered',limit=2),step('selected','columns','first',fields=['issue','day'])],[out('selected','Najstarsze sprawy','csv')]),
 [['Nieszczelność','2026-02-01','Otwarta'],['Zużycie','2026-01-01','Zamknięta'],['Złącze','2026-01-10','Otwarta'],['Uszczelka','2026-01-11','Otwarta']],{'state':'Otwarta'},
 ['Liczba pozycji: 2\nUsterka | Data zgłoszenia\nZłącze | 2026-01-10\nUszczelka | 2026-01-11'],
 ['\ufeff"Usterka";"Data zgłoszenia"\r\n"Złącze";"2026-01-10"\r\n"Uszczelka";"2026-01-11"\r\n'])]
UNSUPPORTED=['Stwórz mi aplikację na Androida z mapą tras rowerowych offline.','Napisz mi aplikację na Androida do edytowania zdjęć gestami.','Zrób mi program na Androida do rozmów przez Bluetooth.']
