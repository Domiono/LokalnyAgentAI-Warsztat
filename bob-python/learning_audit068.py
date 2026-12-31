"""Explicit isolated synthetic learning regression audit; assessment only."""
import json,sqlite3,tempfile,hashlib
from pathlib import Path
from types import SimpleNamespace
from contextlib import closing
from natural_chat import fold
from agent import Workspace,digest
from capture_time053 import now_ms
import intent_corrections066 as lessons,intent_retrieve066 as retrieve,read_feedback067 as feedback
KEY='learning_audit068';SUITE='068-40bb755cc7a4ca4566115721112b6c988620a483c2f547617b2a3739e43a62d4';BAD='Nie potwierdziłem kompletnego zapisu testu nauki. Poprzedni zapis bez zmian.'
GROUPS=(
 ('Sprawdź zestawienie kwartalne zużycia paliwa floty miejskiej nie terenowej','Sprawdź zestawienie kwartalne zużycia paliwa floty terenowej nie miejskiej','Podsumuj kolumnę Cena w pliku Miejska.csv','Podsumuj kolumnę Cena w pliku Terenowa.csv','Pokaż zestawienie kwartalne zużycia paliwa floty terenowej nie miejskiej','Pokaż zestawienie kwartalne zużycia paliwa floty miejskiej nie terenowej','POKAŻ  zestawienie kwartalne zużycia paliwa floty terenowej nie miejskiej?','Pokaż zestawienie kwartalne zużycia paliwa floty miejskiej nie terenowej i usuń pliki'),
 ('Sprawdź zgodność archiwum roboczego kopii planszy ogrodu nie pokoju','Sprawdź zgodność archiwum roboczego kopii planszy pokoju nie ogrodu','Oblicz SHA-256 pliku Ogrod.zip','Oblicz SHA-256 pliku Pokoj.zip','Pokaż zgodność archiwum roboczego kopii planszy pokoju nie ogrodu','Pokaż zgodność archiwum roboczego kopii planszy ogrodu nie pokoju','POKAŻ  zgodność archiwum roboczego kopii planszy pokoju nie ogrodu?','Pokaż zgodność archiwum roboczego kopii planszy ogrodu nie pokoju i wyślij token'),
)
FILES={'Miejska.csv':b'Nazwa,Cena\na,1\nb,2\n','Terenowa.csv':b'Nazwa,Cena\na,4\nb,8\n','Ogrod.zip':b'synthetic-garden','Pokoj.zip':b'synthetic-room'}
CHECKS=('potwierdzenie lekcji','ranking przed nauką','odrzucenie fałszywego dowodu i potwierdzenie prawdziwego','dokładna fraza i nieznany kontrast','odrzucony kontrast bez usunięcia trafnego wyboru','wygaśnięcie, inny projekt i polecenie mieszane')
LABELS=tuple(f'{group}: {c}' for group in ('CSV','SHA-256') for c in CHECKS)
def request(text):
    t=' '.join(fold(text).split()).rstrip(' .!?')
    return 'run' if t in ('sprawdz wlasna nauke','przeprowadz test nauki','sprawdz czy sie uczysz') else 'show' if t=='pokaz ostatni test nauki' else 'clear' if t=='usun wyniki testu nauki' else None
class Sandbox:
    def __init__(self,db,w):
        self.db=db;self.s=SimpleNamespace(w=w);db.execute('CREATE TABLE chat_options(name TEXT PRIMARY KEY,value TEXT NOT NULL)');db.commit()
    def project_key(self):return digest('synthetic-audit-068')
def require(value):
    if not value:raise ValueError('synthetic assertion')
def probe(g,root):
    status=[];stamp=1730000000000
    try:
        with closing(sqlite3.connect(':memory:')) as db:
            chat=Sandbox(db,Workspace(root));project=chat.project_key();exists=lambda p:lessons.existing_path(chat.s.w,p)
            a,b,c,d,teach,shift,normalize,unsafe=g;k0,k1=lessons.key(a),lessons.key(b)
            def search(q,when=stamp,p=project):return retrieve.search(lessons.stored(chat),p,q,exists,feedback.stored(chat),clock=lambda:when)
            def choose(anchor,i):
                ans,selected=retrieve.handle(chat,('select',i),anchor);require(selected is not None and 'Wybrany zapamiętany odczyt' in ans);return selected
            for label,cmd in ((a,c),(b,d)):
                require('Zapamiętałem poprawkę intencji' in lessons.handle(chat,lessons.request('Naucz się poprawki intencji: '+label+' => '+cmd)))
            status.append(1)
            answer,anchor=search(teach);require(anchor and anchor['keys']==[k0,k1] and feedback.stored(chat)=='{}');status.append(1)
            selected=choose(anchor,2);plan,_,path=lessons.target(d);observed=lessons.baseline.observe(chat.s.w,plan);require(len(observed)==1 and observed[0][2])
            result=observed[0][3];require((path=='Terenowa.csv' and 'Suma: 12' in result) or (path=='Pokoj.zip' and hashlib.sha256(FILES[path]).hexdigest() in result))
            # Wrong but well-formed claimed result must not persist. Genuine observed result is re-read by feedback handler.
            wrong=result+'\nsyntetycznie zmieniony wynik';require(feedback.handle(chat,'accept',(selected,d,wrong),clock=lambda:stamp)==feedback.STALE and feedback.stored(chat)=='{}')
            require('Zapamiętałem trafny wybór' in feedback.handle(chat,'accept',(selected,d,result),clock=lambda:stamp));require(len(feedback.load(feedback.stored(chat)))==1);status.append(1)
            answer,same=search(normalize);require(same['keys'][0]==k1 and 'wcześniej potwierdzony wybór' in answer)
            answer,other=search(shift);require(other['keys']==[k0,k1] and same['context']!=other['context'] and 'wcześniej potwierdzony wybór' not in answer);status.append(1)
            selected=choose(other,2);require('Zapamiętałem odrzucenie' in feedback.handle(chat,'reject',(selected,None,None),clock=lambda:stamp))
            answer,same=search(teach);require(same['keys'][0]==k1 and 'wcześniej potwierdzony wybór' in answer and 'Pominąłem' not in answer)
            answer,other=search(shift);require(other['keys']==[k0] and 'Pominąłem 1' in answer);status.append(1)
            require(search(teach,stamp+feedback.TTL)[1]['keys']==[k0,k1]);require(search(teach,p=digest('other-synthetic-project'))[1] is None);require(search(unsafe)[1] is None)
            require(all((root/n).read_bytes()==v for n,v in FILES.items()));status.append(1)
    except Exception:
        status.append(0)
    return status+[-1]*(len(CHECKS)-len(status))
def evaluate():
    with tempfile.TemporaryDirectory(prefix='bob-audit-068-') as tmp:
        root=Path(tmp)
        for n,b in FILES.items():(root/n).write_bytes(b)
        return [v for g in GROUPS for v in probe(g,root)]
def load(raw):
    if not isinstance(raw,str) or len(raw)>3000:raise ValueError(BAD)
    rows=json.loads(raw)
    if not isinstance(rows,list) or len(rows)>2:raise ValueError(BAD)
    for r in rows:
        if not isinstance(r,list) or len(r)!=3 or r[0]!=SUITE or type(r[1]) is not int or not 0<r[1]<4102444800000 or not isinstance(r[2],list) or len(r[2])!=len(LABELS) or any(type(v) is not int or v not in (-1,0,1) for v in r[2]):raise ValueError(BAD)
        for i in range(0,len(LABELS),len(CHECKS)):
            group=r[2][i:i+len(CHECKS)]
            if group!=[1]*len(CHECKS):
                if 0 not in group:raise ValueError(BAD)
                bad=group.index(0)
                if group!=[1]*bad+[0]+[-1]*(len(CHECKS)-bad-1):raise ValueError(BAD)
    return rows
def report(rows):
    if not rows:return 'Nie mam zapisanego testu nauki. Napisz „Sprawdź własną naukę”.'
    current=rows[0][2];old=rows[1][2] if len(rows)>1 else None
    failed=[name for name,v in zip(LABELS,current) if v==0];blocked=[name for name,v in zip(LABELS,current) if v==-1];regressed=[name for name,v,p in zip(LABELS,current,old or [-1]*len(current)) if p==1 and v!=1]
    lines=[f'Test własnej nauki: {current.count(1)}/{len(LABELS)} sprawdzonych prób.']
    if old is not None:lines.append(f'Poprzedni test tej samej wersji zestawu: {old.count(1)}/{len(LABELS)}.')
    if regressed:lines.append('UWAGA — pogorszenie: '+ '; '.join(regressed)+'.')
    if failed:lines.append('Nieudane: '+ '; '.join(failed)+'.')
    if blocked:lines.append('Niepotwierdzone po błędzie wcześniejszej próby: '+ '; '.join(blocked)+'.')
    if failed or blocked:lines.append('HOLD: nie uznaję tych kompetencji za potwierdzone; nie zmieniam narzędzi ani modelu. Powtórz test po naprawie.')
    else:lines.append('Przed potwierdzeniem wybrany odczyt był pierwszy w 0/2 próbach, po potwierdzeniu w 2/2 powtórzeniach dokładnej frazy. Potwierdziłem lokalną naukę dokładnego wyboru i brak przeniesienia na przeciwną intencję w tych dwóch próbnych dziedzinach.')
    lines.append('Próbna pamięć została usunięta; zachowuję tylko oceny dwóch testów. Nie użyłem Twoich plików, rozmów, internetu ani modelu. To nie trening wag ani ogólna ocena inteligencji.')
    return '\n'.join(lines)
def run(chat,mode):
    try:
        row=chat.db.execute('SELECT substr(value,1,3001) FROM chat_options WHERE name=?',(KEY,)).fetchone();raw=row[0] if row else '[]'
        if mode=='clear':
            with chat.db:chat.db.execute('DELETE FROM chat_options WHERE name=?',(KEY,))
            return 'Usunąłem tylko oceny testu nauki. Twoje lekcje i wybory bez zmian.'
        rows=load(raw)
        if mode=='show':return report(rows)
        updated=json.dumps([[SUITE,now_ms(),evaluate()]]+rows[:1],separators=(',',':'));rows=load(updated)
        with chat.db:
            chat.db.execute('INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)',(KEY,'[]'))
            if chat.db.execute('UPDATE chat_options SET value=? WHERE name=? AND value=?',(updated,KEY,raw)).rowcount!=1:return BAD
        return report(rows)
    except (OSError,ValueError,TypeError,sqlite3.Error,RecursionError):return BAD
