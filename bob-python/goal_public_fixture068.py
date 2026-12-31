"""Public synthetic body, exact existing natural (not a new command) route."""
import public_web,research
Q="Jak działa falownik Sigma?"
Q_ASCII="Jak dziala falownik Sigma?"
QUERY=research.query(Q)
EXPLICIT="Przeszukaj internet falownik Sigma"
URL="https://example.com/sigma-goal068"
BODY="Falownik Sigma działa przez fikcyjną zmianę sygnału w przykładowym dokumencie."
EXPECTED="Korzystam lokalnie z poprzedniego potwierdzonego odczytu tego samego pytania."
def search(q):
 assert q in (QUERY,"falownik Sigma"),q
 return {"query":q,"provider":"Synthetic QA","links":[{"url":URL,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"}]}
def read(u):
 assert u==URL
 return public_web.extract(("<title>Synthetic QA</title><p hidden>UNVERIFIED 9999</p><p>"+BODY+"</p><nav><a href='/manual'>Instrukcja</a></nav>").encode(),u)
