"""Existing fallback after irrelevant general result, then observed references."""
from research_independent_fixture068 import *
DECOY="https://example.net/irrelevant"
READS=[DECOY]+URLS+REFS
RESTRICTED="Sprawdziłem dodatkowo tylko publiczny zakres: polskiej Wikipedii."
def search(q):
 assert q==QUERY,q
 return {"query":q,"provider":"Publiczne wyniki DuckDuckGo (HTML, bez logowania)","links":[{"url":DECOY,"label":"Synthetic QA","snippet":"Fotosynteza UNVERIFIED 9999"}]}
def specialized(scope,q):
 assert (scope,q)==("wiki",QUERY),(scope,q)
 return {"query":q,"provider":"Wyniki tylko z polskiej Wikipedii","links":[{"url":u,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for u in [DECOY]+URLS]}
EXTRA="Dodatkowy akapit testowy o kalibracji czujnika nie jest podsumowaniem tematu."
HTML=list(HTML);HTML[0]=HTML[0].replace("</main>","<p>"+EXTRA+"</p></main>")
def read(u):
 if u==DECOY:return public_web.extract(b"<title>Not relevant</title><p>This document describes a fictional unrelated topic.</p>",u)
 return public_web.extract((HTML[URLS.index(u)] if u in URLS else ALT_HTML[REFS.index(u)]).encode(),u)
