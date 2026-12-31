"""Fictional natural queries and genuine synthetic HTML body.
The numeric conflict sits in later indexed body paragraphs, not main citations.
"""
import public_web,research,current_research066
Q="Jaka jest masa silnika Vega?"
QUERY=research.query(Q)
EXPLICIT="Przeszukaj internet masa silnika Vega"
CURRENT="Czy program Helios nadal działa?"
CURRENT_ASCII="Czy program Helios nadal dziala?"
CURRENT_Q=current_research066.request(CURRENT)+" aktualny stan"
UNKNOWN="Co to jest fikcyjny stop Zorax?"
UNKNOWN_Q=research.query(UNKNOWN)
URLS=["https://example.com/vega-evidence","https://example.org/vega-evidence"]
CURRENT_URLS=["https://example.net/helios-current","https://example.edu/helios-current"]
UNKNOWN_URL="https://example.io/zorax"
INTRO=["Masa silnika Vega jest opisana w fikcyjnym przykładowym dokumencie pierwszego źródła.","Masa silnika Vega została opisana w fikcyjnym przykładowym dokumencie drugiej witryny."]
NUMERIC=["Masa silnika Vega wynosi 5 kg w fikcyjnym przykładzie testowym.","Masa silnika Vega wynosi 7 kg w fikcyjnym przykładzie testowym."]
CURRENT_BODY=["Program Helios działa w fikcyjnym przykładzie testowym pierwszego dokumentu.","Program Helios działa w innym fikcyjnym przykładzie testowym drugiego dokumentu."]
CONFLICT="Odczytane deklaracje zawierają różne wartości w tym samym dosłownym opisie."
CURRENT_NOTE="Odczyt przeprowadzono teraz, ale nie potwierdza to stanu aktualnego."
def search(q):
 assert q in (QUERY,"masa silnika Vega",CURRENT_Q,UNKNOWN_Q),q
 u=URLS if q in (QUERY,"masa silnika Vega") else CURRENT_URLS if q==CURRENT_Q else [UNKNOWN_URL]
 return {"query":q,"provider":"Synthetic QA","links":[{"url":x,"label":"Synthetic QA","snippet":"UNVERIFIED 9999"} for x in u]}
def read(u):
 if u in URLS:
  i=URLS.index(u);html="<title>Synthetic QA</title><p>"+INTRO[i]+"</p><p>"+NUMERIC[i]+"</p><p hidden>Masa silnika Vega wynosi 99 kg w fikcyjnym przykładzie testowym.</p>"
 elif u in CURRENT_URLS:
  i=CURRENT_URLS.index(u);html='<head><title>Synthetic QA</title><meta property="article:published_time" content="2025-01-02"></head><body><p>'+CURRENT_BODY[i]+"</p></body>"
 elif u==UNKNOWN_URL:html="<title>fikcyjny stop Zorax</title><p>Unrelated material describing a completely different subject.</p><p hidden>fikcyjny stop Zorax UNVERIFIED 9999</p>"
 else:raise AssertionError(u)
 return public_web.extract(html.encode(),u)
