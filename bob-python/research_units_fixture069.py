from research_measure_fixture067 import Q,Q_ASCII,URLS
import public_web
FOLLOW="Ktory jest lzejszy i o ile?"
TRACE="Skad ta liczba?"
BODY=["Urządzenie Alfa: wartość masy wynosi 7,5 kg w fikcyjnym przykładzie testowym.","Urządzenie Beta: wartość masy wynosi 4000 g w fikcyjnym przykładzie testowym."]
EXPECTED="Różnica (masa): 3.5 kg."
CONVERT="Przeliczenie dokładne: 7.5 kg = 7.5 kg; 4000 g = 4 kg."
TRACE_EXPECT="To różnica obliczona lokalnie z dwóch zapisanych wartości"
def search(q):
 assert q in ("Urządzenie Alfa masy","Urządzenie Beta masy","Urzadzenie Alfa masy","Urzadzenie Beta masy"),q
 return {"provider":"Synthetic QA","query":q,"links":[{"url":URLS[0 if "Alfa" in q else 1],"label":"Synthetic QA","snippet":"UNVERIFIED 9999"}]}
def read(u):
 return public_web.extract(("<title>Synthetic QA</title><p>"+BODY[URLS.index(u)]+"</p>").encode(),u)
TRACE_INPUT="Skad 4000 g?"
INPUT_EXPECT="To wartość wejściowa powyższego obliczenia"
