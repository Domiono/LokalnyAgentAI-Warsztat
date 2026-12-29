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
q2="Ile zapłacę za dwie doby z jedną porcją proszku, ile mam mieć z kaucją i czy dowozicie?"
s4=select_sources(a,q2);r4=answer(s4,q2)
assert r4 and "287 zł" in r4,r4
s5=select_sources(a,f,q2);r5=answer(s5,f,q2)
assert r5 and "274 zł" in r5,r5
g2="Czy 75% czy 60% skali rozdzielczości 1920x1080 usunie FPS?"
gs2=select_sources([anchor(read_url(u))],g2);r6=answer(gs2,g2)
assert r6 and "1440×810" in r6 and "1152×648" in r6 and "64%" in r6,r6
print(json.dumps({"synthetic":safe_answer(r,s),"followup":safe_answer(r2,s2),"real_public_document":safe_answer(r3,gs),"two_days":safe_answer(r4,s4),"followup_two_days":safe_answer(r5,s5),"two_scales":safe_answer(r6,gs2),"status":"PASS","no_model":True},ensure_ascii=False))
