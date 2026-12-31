import public_web
Q="Co to jest fotosynteza i czym jest grawitacja?"
Q2="Co to jest Silnik Orion i czym jest Silnik Delta?"
Q3="Co to jest Silnik Alfa i czym jest Silnik Beta?"
QUERIES=["fotosynteza","grawitacja","silnik orion","silnik alfa","silnik beta"]
URLS=["https://example.com/two-photos069","https://example.org/two-gravity069","https://example.net/two-both069","https://example.com/two-alfa069","https://example.org/two-missing069"]
BODY=[["Fotosynteza przekształca energię światła na energię chemiczną w publicznym przykładzie testowym."],["Grawitacja opisuje przyciąganie mas w fikcyjnym publicznym dokumencie testowym."],
      ["Silnik Orion jest opisanym w fikcyjnym źródle przykładowym programem.","Silnik Delta jest odrębnym fikcyjnym programem opisanym w tej samej dokumentacji."],
      ["Silnik Alfa jest programem opisanym w fikcyjnym publicznym dokumencie testowym."],["This is unrelated material; the requested program is not described."]]
EXPECTED="Pytania z pełnym pasującym odczytem: 2/2."
PARTIAL="Pytania z pełnym pasującym odczytem: 1/2."
REUSE="Drugie pytanie: wystarczył zachowany rzeczywiście odczytany fragment; bez nowego wyszukiwania."
def search(q):
 # Original baseline sends one combined provider query.
 if q=="fotosynteza i czym jest grawitacja":indices=[0,1]
 else:
  assert q in QUERIES,q
  indices=[[0],[0,1],[2],[3],[4]][QUERIES.index(q)]
 return {"provider":"Synthetic QA","query":q,"links":[{"url":URLS[i],"label":"Synthetic QA","snippet":"UNVERIFIED Silnik Beta"} for i in indices]}
def html(i):
 return "<title>Synthetic QA</title>"+''.join("<p>"+x+"</p>" for x in BODY[i])+"<p hidden>UNVERIFIED Silnik Beta</p>"
def read(u):return public_web.extract(html(URLS.index(u)).encode(),u)
