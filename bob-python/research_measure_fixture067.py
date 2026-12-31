import public_web
Q="Czym różnią się Urządzenie Alfa i Urządzenie Beta pod względem masy?"
Q_ASCII="Czym roznia sie Urzadzenie Alfa i Urzadzenie Beta pod wzgledem masy?"
FOLLOW="Który jest lżejszy i o ile?"
URLS=["https://example.com/alfa","https://example.org/beta"]
BODY=["Urządzenie Alfa: wartość masy wynosi 7,5 kg w fikcyjnym przykładzie testowym.","Urządzenie Beta: wartość masy wynosi 4 kg w fikcyjnym przykładzie testowym."]
EXPECTED="Różnica (masa): 3.5 kg."
def search(q):
 assert q in ("Urządzenie Alfa masy","Urządzenie Beta masy"),q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":URLS[0 if "Alfa" in q else 1],"label":"Synthetic QA","snippet":"UNVERIFIED 9999"}]}
def read(u):
 return public_web.extract(("<title>Synthetic QA</title><p>"+BODY[URLS.index(u)]+"</p>").encode(),u)
