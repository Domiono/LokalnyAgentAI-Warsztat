import json
FILES={'orders.csv':b'order_id,product_id,region\nAQ77,BK91,west\nAQ77,BK92,east\nAQ77,BK91,north\n', 'later.csv':b'order_id,product_id,region\nAQ77,BK91,west\nAQ77,BK92,west\n'}
FIXED=b'order_id,product_id,region\nAQ77,BK91,west\nAQ77,BK92,east\nAQ78,BK91,north\n'
STEPS=[
 ('Zapamietaj, ze w orders.csv para order_id i product_id musi byc unikalna','NIEZGODNE. Rekordy 3; grupy powtórzonych par 1'),
 ('Sprawdz zapamietany klucz zlozony w orders.csv','NIEZGODNE. Rekordy 3; grupy powtórzonych par 1'),
 ('Sprawdz zapamietany klucz zlozony w orders.csv',': ZGODNE. Rekordy 3; grupy powtórzonych par 0'),
 ('Sprawdz klucz zlozony w later.csv wedlug wymagania z orders.csv',': ZGODNE. Rekordy 2; grupy powtórzonych par 0'),
 ('Sprawdz zapamietany klucz zlozony w later.csv','Nie mam zapamiętanego klucza'),
 ('Zapamietaj klucz zlozony w orders.csv: order_id i region','inny zapamiętany klucz'),
 ('Zmien klucz zlozony w orders.csv: order_id i region',': ZGODNE. Rekordy 3'),
 ('Sprawdz klucz zlozony w later.csv wedlug wymagania z orders.csv','NIEZGODNE. Rekordy 2; grupy powtórzonych par 1'),
 ('Usun zapamietany klucz zlozony w orders.csv','Usunąłem wymaganie klucza'),
 ('Sprawdz zapamietany klucz zlozony w orders.csv','Nie mam zapamiętanego klucza'),
]
def verify(i,a,raw,proof):
 data=json.loads(raw)
 for value in ('AQ77','AQ78','BK91','BK92','west','east','north','orders.csv','later.csv'):
  assert value not in raw and value not in a,(i,value)
 if i==0:assert list(data.values())==[['order_id','product_id']];proof['raw']=raw
 if 1<=i<=5:assert raw==proof['raw']
 if i in (6,7):assert list(data.values())==[['order_id','region']]
 if i>=8:assert data=={}
 if i==0:assert 'Numery rekordów: 2, 4' in a
 if i==7:assert 'Numery rekordów: 2, 3' in a
