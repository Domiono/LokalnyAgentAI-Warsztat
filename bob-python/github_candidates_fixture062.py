import base64,hashlib,json
Q="Godot pathfinding"
REPOS=["demo/alpha","demo/beta","demo/unread"]
def search(scope,q):
 assert (scope,q)==("github",Q),(scope,q)
 return {"query":q,"provider":"Synthetic QA","links":[{"url":"https://github.com/"+r,"label":r,"snippet":"unverified snippet"} for r in REPOS]}
def fetch(path):
 repo=path.removeprefix("/repos/").removesuffix("/readme")
 assert repo in REPOS[:2],path
 url="https://github.com/"+repo;alpha=repo==REPOS[0]
 if path.endswith("/readme"):
  if not alpha:raise OSError("QA unavailable")
  body=b"# Example\n\nA public Godot pathfinding example demonstrates navigation in a synthetic project.\n"
  v={"path":"README.md","type":"file","encoding":"base64","size":len(body),"sha":hashlib.sha1(f"blob {len(body)}\0".encode()+body).hexdigest(),"html_url":url+"/blob/main/README.md","content":base64.b64encode(body).decode()}
 else:v={"full_name":repo,"html_url":url,"private":False,"visibility":"public","archived":not alpha,"disabled":False,"fork":False,"stargazers_count":32,"forks_count":4,"open_issues_count":3,"default_branch":"main","pushed_at":"2026-01-02T03:04:05Z","license":{"spdx_id":"MIT" if alpha else "NOASSERTION"}}
 return json.dumps(v).encode()
