import json
import web_search as w
import public_web
q = "Godot documentation"
result = w.search(q)
assert result["query"] == q and 0 < len(result["links"]) <= 5
for row in result["links"]:
    public_web.validate(row["url"])
    assert row["label"]
proof = {"provider": result["provider"], "links": result["links"], "read": None}
try:
    page = public_web.read_url(result["links"][0]["url"])
    proof["read"] = {"status": "ok", "url": page["url"], "title": page["title"]}
except Exception as error:
    proof["read"] = {"status": "unavailable", "reason": str(error)[:150]}
print(json.dumps(proof, ensure_ascii=False))
