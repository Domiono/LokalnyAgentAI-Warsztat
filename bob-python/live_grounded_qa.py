import os,json
from public_web import read_url
from page_evidence import anchor
from grounded_evidence import select_sources,safe_answer
from grounded_math import answer
base="https://raw.githubusercontent.com/Domiono/LokalnyAgentAI-Warsztat/"+os.environ["GITHUB_SHA"]+"/bob-android/qa-fixtures/"
a=[anchor(read_url(base+"terms.html")),anchor(read_url(base+"product.html"))]
q="Ile zapłacę za dobę z jedną porcją proszku, ile mam mieć z kaucją i czy dowozicie?"
s=select_sources(a,q);r=answer(s,q)
assert r and "60 zł" in r and "240 zł" in r and "Brak dowozu" in r,r
f="a bez proszku?";s2=select_sources(a,f,q);r2=answer(s2,f,q)
assert r2 and "227 zł" in r2,r2
u="https://docs.godotengine.org/en/4.8/tutorials/3d/resolution_scaling.html"
g="Czy zejście do 75% na pewno usunie spadki FPS? Z rozdzielczości 1920x1080"
gs=select_sources([anchor(read_url(u))],g);r3=answer(gs,g)
assert r3 and "1440×810" in r3 and "43,75%" in r3 and "CPU" in r3,r3
print(json.dumps({"synthetic":safe_answer(r,s),"followup":safe_answer(r2,s2),"real_public_document":safe_answer(r3,gs),"status":"PASS","no_model":True},ensure_ascii=False))
