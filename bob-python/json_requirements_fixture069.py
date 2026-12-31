import json
FILES={'config.json':b'{"limit":"not a number","enabled":true,"temporary":9,"payload":"private sample value"}','new.json':b'{"limit":8,"enabled":false,"temporary":true,"payload":"different sample value"}'}
FIXED=b'{"limit":12,"enabled":true,"payload":"private sample value"}'
STEPS=[
 ("Zapamietaj wymaganie JSON w config.json: pole limit ma byc liczba","0/1 zgodnych"),
 ("Zapamietaj wymaganie JSON w config.json: pole enabled ma byc logiczna","1/2 zgodnych"),
 ("Zapamietaj wymaganie JSON w config.json: pole temporary ma byc brak","1/3 zgodnych"),
 ("Zapamietaj wymaganie JSON w config.json: pole limit ma byc tekst","inne wymaganie"),
 ("Sprawdz zapamietane wymagania JSON w config.json","3/3 zgodnych"),
 ("Sprawdz JSON new.json wedlug zapamietanych wymagan z config.json","2/3 zgodnych"),
 ("Sprawdz zapamietane wymagania JSON w new.json","Nie mam zapamiętanego wymagania"),
 ("Zmien wymaganie JSON w config.json: pole limit ma byc tekst","2/3 zgodnych"),
 ("Usun wymaganie JSON w config.json: pole limit","Usunąłem wymaganie JSON"),
 ("Sprawdz zapamietane wymagania JSON w config.json","2/2 zgodnych"),
]
def verify(i,a,raw,proof):
 data=json.loads(raw);rows=list(data.values());assert len(rows)==1
 assert 'private sample value' not in raw and 'different sample value' not in raw
 assert 'private sample value' not in a and 'different sample value' not in a and 'not a number' not in a
 if i==2:assert rows[0]=={'limit':'number','enabled':'boolean','temporary':'absent'};proof['raw']=raw
 if i in (3,4,5,6):assert raw==proof['raw']
 if i==7:assert rows[0]['limit']=='string'
 if i>=8:assert rows[0]=={'enabled':'boolean','temporary':'absent'}
