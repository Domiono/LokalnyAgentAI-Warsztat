import public_web,research
Q="Jaka jest masa silnika Vega?"
QUERY=research.query(Q)
FOLLOW="Wedlug tych zrodel moc Silnik Vega"
MISSING="Wedlug tych zrodel dlugosc Silnik Vega"
URLS=["https://example.com/vega-table069","https://example.org/vega-table069","https://example.net/vega-unreliable069"]
ROWS=[[["Silnik Vega","Masa","5 kg"],["Silnik Vega","Moc","100 W"]],[["Silnik Vega","Masa","7 kg"],["Silnik Vega","Moc","120 W"]],[["Silnik Vega","Masa","99 kg"]]]
EXPECTED='Tabela 1, wiersz 2: „Silnik Vega” | „Masa” | „5 kg”'
NEXT='Tabela 1, wiersz 3: „Silnik Vega” | „Moc” | „100 W”'
def search(q):
 assert q==QUERY,q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 999 kg"} for u in URLS]}
def html(i):
 if i==2:return "<title>Synthetic QA</title><table><tr><th>Produkt</th><th>Parametr</th><th>Wartosc</th></tr><tr><td>Silnik Vega</td><td colspan='2'>Masa 99 kg</td></tr></table>"
 return "<title>Synthetic QA</title><table><tr><th>Produkt</th><th>Parametr</th><th>Wartosc</th></tr>"+''.join("<tr>"+''.join("<td>"+c+"</td>" for c in r)+"</tr>" for r in ROWS[i])+"<tr hidden><td>Silnik Vega</td><td>Dlugosc</td><td>99 km</td></tr></table>"
def read(u):return public_web.extract(html(URLS.index(u)).encode(),u)
