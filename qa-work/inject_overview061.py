"""Inject only a synthetic repository's metadata/readme in a disposable QA checkout."""
import os,sys,json,base64,hashlib
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
repo="demo/atlas";url="https://github.com/"+repo
meta={"full_name":repo,"html_url":url,"private":False,"visibility":"public","archived":True,"disabled":False,"fork":False,"stargazers_count":32,"forks_count":4,"open_issues_count":3,"default_branch":"main","pushed_at":"2026-01-02T03:04:05Z","license":{"spdx_id":"MIT"}}
body=b"An unsafe introductory line starts here.\nhttps://example.org\nThis must not become a quotation.\n\nA safe independent paragraph contains enough words.\n"
read={"path":"README.md","type":"file","encoding":"base64","size":len(body),"sha":hashlib.sha1(f"blob {len(body)}\0".encode()+body).hexdigest(),"html_url":url+"/blob/main/README.md","content":base64.b64encode(body).decode()}
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/GithubIssueDetail060.java";s=p.read_text()
needle=" static byte[] fetch(String path)throws Exception{"
assert s.count(needle)==1 and "QA OVERVIEW ONLY" not in s
stub='\n  // QA OVERVIEW ONLY\n  if(path.equals("/repos/demo/atlas"))return '+json.dumps(json.dumps(meta))+'.getBytes(StandardCharsets.UTF_8);\n  if(path.equals("/repos/demo/atlas/readme"))return '+json.dumps(json.dumps(read))+'.getBytes(StandardCharsets.UTF_8);\n'
p.write_text(s.replace(needle,needle+stub))
