from research_synthesis_fixture068 import *
REFRESH="Odswiez zrodlo S2"
REPORT="Zapisz raport z researchu"
EXPECTED="Zachowuję numery źródeł i ponownie porównuję zachowane cytaty."
MISSING="Nie potwierdziłem pełnego pasującego tekstu w nowym odczycie."
def html(i,stage):
 if stage==2:return "<title>Unrelated</title><p>This is fictional unrelated material, not the requested body.</p>"
 v=NUMERIC[i] if stage==0 else NUMERIC[0]
 return '<head><meta property="article:published_time" content="2025-01-02"></head><body><p>'+INTRO[i]+"</p><p>"+v+"</p><p hidden>Masa silnika Vega wynosi 99 kg w fikcyjnym przykładzie testowym.</p></body>"
def reader():
 seen=[]
 def f(u):
  i=URLS.index(u);stage=seen.count(u);seen.append(u)
  assert i==1 or stage==0,(u,stage)
  return public_web.extract(html(i,min(stage,2)).encode(),u)
 return f,seen
