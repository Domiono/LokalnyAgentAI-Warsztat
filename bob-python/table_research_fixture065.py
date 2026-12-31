import public_web
Q="Porownaj tabele w internecie: Silnik Alfa; wiersz wersja podstawowa; kolumna pamiec"
BAD="Porownaj tabele w internecie: moje konto; wiersz wersja; kolumna pamiec"
QUERY="Silnik Alfa wersja podstawowa pamiec"
READS=["https://example.com/manual","https://example.edu/ambiguous","https://example.org/article"]
URLS=[READS[0],READS[2]]
EXPECTED="Wartości różnią się zapisem"
def search(q):
 assert q==QUERY,q
 return {"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"9999 GB UNVERIFIED"} for u in READS],"query":q}
def read(u):
 html='<title>Silnik Alfa</title><p>Silnik Alfa ma tabelę z przykładowymi danymi testowymi w pamięci.</p><table><tr><th>Wersja</th><th>Pamięć</th></tr><tr><td>Wersja podstawowa</td><td>'+("16 GB" if u==READS[0] else "32 GB")+'</td></tr>'+('<tr><td>Wersja podstawowa</td><td>9999 GB</td></tr>' if u==READS[1] else '')+'</table>'
 return public_web.extract(html.encode(),u)
