import public_web
Q="Przeszukaj internet silnik Rho masa"
QUERY="silnik Rho masa"
FOLLOW="Co zmieniło się w źródle S1?"
FOLLOW_ASCII="Co zmienilo sie w zrodle S1?"
URLS=["https://example.com/rho-drift","https://example.org/rho-drift"]
BEFORE="Silnik Rho masa wynosi 5 kg w fikcyjnym przykładzie testowym."
AFTER="Silnik Rho masa wynosi 7 kg w fikcyjnym przykładzie testowym."
BODY2="Silnik Rho masa została opisana w drugim fikcyjnym źródle."
EXPECTED="Ten sam opis poza wartością: 5 kg → 7 kg."
def search(q):
 assert q==QUERY,q
 return {"query":q,"provider":"Synthetic QA","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for u in URLS]}
def read(u,changed=False):
 assert u in URLS
 v=BODY2 if u==URLS[1] else AFTER if changed else BEFORE
 return public_web.extract(("<title>Synthetic QA</title><p hidden>Silnik Rho masa wynosi 99 kg w fikcyjnym przykładzie testowym.</p><p>"+v+"</p>").encode(),u)
