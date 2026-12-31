import public_web,research
Q="Przeszukaj internet agregat Orion ochrona termiczna"
QUERY="agregat Orion ochrona termiczna"
Q2="Przeszukaj internet pompa Lunos serwis hydrauliczny"
QUERY2="pompa Lunos serwis hydrauliczny"
Q3="Przeszukaj internet kamera Nadir matryca optyczna"
QUERY3="kamera Nadir matryca optyczna"
URLS=["https://example.com/orion-thermal","https://example.org/orion-thermal","https://example.net/lunos-pump","https://example.edu/lunos-service","https://example.io/nadir-camera"]
BODY=["Ochrona termiczna jest opisana w fikcyjnej instrukcji agregatu testowego.","Ochrona termiczna występuje w niezwiązanym fikcyjnym przykładzie testowym.","Pompa Lunos jest opisana w fikcyjnej dokumentacji produktu.","Serwis hydrauliczny jest opisany w osobnym fikcyjnym dokumencie.","Kamera Nadir jest opisana w fikcyjnej instrukcji produktu."]
HTML=["<main><h2>Agregat Orion</h2><p>"+BODY[0]+"</p></main>","<title>Agregat Orion</title><p>"+BODY[1]+"</p>","<p>"+BODY[2]+"</p>","<p>"+BODY[3]+"</p>","<p>"+BODY[4]+"</p><p hidden>Matryca optyczna UNVERIFIED 9999</p>"]
CONTEXT="Dopasowanie z kontekstem sekcji (nagłówek + cytat, nie sam cytat)"
DISTRIBUTED="Wszystkie hasła występują w różnych fragmentach"
MISSING="W odczytanych akapitach brakuje haseł: matryca, optyczna."
def search(q):
 assert q in (QUERY,QUERY2,QUERY3),q
 links=URLS[:2] if q==QUERY else URLS[2:4] if q==QUERY2 else URLS[4:]
 return {"query":q,"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for u in links]}
def read(u):
 return public_web.extract(HTML[URLS.index(u)].encode(),u)
