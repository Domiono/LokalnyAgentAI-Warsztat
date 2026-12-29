import docs_discovery,public_web,research,json
q="Czy do przeniesienia modelu z Blendera do Godot 4.8 lepiej użyć GLB czy osobnych plików glTF? Chcę zachować tekstury."
query=research.query(q)
print("Ordinary question routed:",query,flush=True)
d=docs_discovery.search(query);print("Discovered from official inventories:",json.dumps(d,ensure_ascii=False),flush=True)
sources=[]
for row in d["links"]:
 try:
  r=public_web.read_url(row["url"])
  print("READ",r["url"],r["title"],flush=True)
  body=[s for s in r["evidence"] if len(s)>45 and any(x in s.lower() for x in ("gltf","glb","texture","export","import"))]
  print("matching body blocks",len(body),"; previews:",json.dumps([ " ".join(x.split()[:20]) for x in body[:2]],ensure_ascii=False),flush=True)
  sources.append((r["url"],body))
 except Exception as e:print("LIMIT",row["url"],type(e).__name__,str(e)[:100],flush=True)
assert len({public_web.validate(u)[0] for u,b in sources if b})>=2,"Need body evidence from two distinct official host names."
print("PASS: public official docs, two real distinct hosts and body text, no URL pasted",flush=True)
