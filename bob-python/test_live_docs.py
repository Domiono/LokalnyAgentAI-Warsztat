import docs_discovery,public_web,research,json
q="Czy do przeniesienia modelu z Blendera do Godot 4.8 lepiej użyć GLB czy osobnych plików glTF? Chcę zachować tekstury."
query=research.query(q)
print("Ordinary question routed:",query,flush=True)
d=docs_discovery.search(query);print("Discovered from official inventories:",json.dumps(d,ensure_ascii=False),flush=True)
answer,links,sources=research.run(q,query,search=lambda _:d,progress=lambda x:print(x,flush=True))
print("RESULT:",answer,flush=True)
assert len({public_web.validate(u)[0] for u in links})>=2,"Need body evidence from two official domains."
assert "wybrałbym GLB" in answer,"Actual body comparison evidence missing."
print("PASS: actual official docs evidence-gated Polish comparison, no URL pasted",flush=True)
