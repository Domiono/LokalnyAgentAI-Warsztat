"""One-shot exact released Git tree plus bounded reviewed seven-file disposable overlay."""
import hashlib,json,subprocess,sys,os
from pathlib import Path
BASE='06a4453d88844f3fd8e9092c0d3f667f1b8ef180'
TREE='a58676523a7608eceee10f4575ce3ae963971ac5'
BASE_MAP='d6e6ea360d076cdf9a623499a2d52ed01a273284a0498fe04795482a7378e10a'
OVERLAY_MAP='219e7fc435a2395ec18c8c119b8ae48396c6c1c459b3c1191bcf35811cab6713'
QA_PAYLOAD={'qa-work/pracus-browser-scope072-QA.txt': '763e7cad45258ae4a8dc49d150417fbad4c4185715b63a70aeb45c8d483e5aff', 'qa-work/browser-scope072/windows_scope072_ui.py': '7d110a021ab3de83fbbbc169f857057675f7f54cb0f9f28baaa74d6dd0cc1392', 'qa-work/browser-scope072/android_scope072_ui.py': '228681834c8a8993da697d65b0038d0b3b31594b8e2b3f7d181d200e0474fd4e', 'qa-work/browser-scope072/BrowserScopeProbe072.java': 'f54a66450dc86571504a7c85a4e9bc4d37e6c0f03a89a91c25ce427deed00150', 'qa-work/browser-scope072/test_scope_http072.py': 'ba3b849e7e1727100c2411a49514e973d05f544f13e1e7188441807992b19b29', 'qa-work/browser-scope072/overlay/bob-python/browser_review_gui071.py': '0697b39bf7b2f903ca2e07675080d2fa3dbc19d4935c38e4970a5ddad6caba1e', 'qa-work/browser-scope072/overlay/bob-python/gui.py': '0dbf191a206d5041610aa33bc2f43d74e0b3903612bcf39fbbe7fb5d1afdc005', 'qa-work/browser-scope072/overlay/bob-android/src/pl/localagent/ai/NativeBrowserReview070.java': '9a6ee1164c20da24866b0e8979b005b68b8b6acec77d94a768f39fb050305911', 'qa-work/browser-scope072/overlay/bob-android/src/pl/localagent/ai/BrowserScope072.java': 'c2267c755619744e19fd1cae79de03809f1b7d395f72cf4e5ae62fbf07f2d7ff', 'qa-work/browser-scope072/overlay/bob-android/src/pl/localagent/ai/BrowserPanel.java': 'd56ffab2c9640d0399402190fa77c1379f4f89dadfb7ccc60d07445c09f7b407', 'qa-work/browser-scope072/overlay/bob-android/src/pl/localagent/ai/MainActivity.java': 'a4af2dae6221d6abb6fbb8c5f9a8bf1da1d940a61ce2bc714a6585dd0b5ff99c', 'qa-work/browser-scope072/overlay/bob-android/src/pl/localagent/ai/BrowserReviewUi071.java': '58be6c93c4638279130a35c860b95a8bed1d2206c07590452df0abab71dc677d'}
EXPECTED=['.github/workflows/bob-browser-scope072-QA.yml', 'qa-work/browser-scope072/BrowserScopeProbe072.java', 'qa-work/browser-scope072/android_scope072_ui.py', 'qa-work/browser-scope072/materialize_scope072.py', 'qa-work/browser-scope072/overlay/bob-android/src/pl/localagent/ai/BrowserPanel.java', 'qa-work/browser-scope072/overlay/bob-android/src/pl/localagent/ai/BrowserReviewUi071.java', 'qa-work/browser-scope072/overlay/bob-android/src/pl/localagent/ai/BrowserScope072.java', 'qa-work/browser-scope072/overlay/bob-android/src/pl/localagent/ai/MainActivity.java', 'qa-work/browser-scope072/overlay/bob-android/src/pl/localagent/ai/NativeBrowserReview070.java', 'qa-work/browser-scope072/overlay/bob-python/browser_review_gui071.py', 'qa-work/browser-scope072/overlay/bob-python/gui.py', 'qa-work/browser-scope072/test_scope_http072.py', 'qa-work/browser-scope072/windows_scope072_ui.py', 'qa-work/pracus-browser-scope072-QA.txt']
DELTA={'bob-android/src/pl/localagent/ai/BrowserPanel.java': {'after': 'd56ffab2c9640d0399402190fa77c1379f4f89dadfb7ccc60d07445c09f7b407', 'before': '81aebcbc6b177d527fdc85fa93e53a923ebec33b5043a93d6ddc6f2c642664e7'}, 'bob-android/src/pl/localagent/ai/BrowserReviewUi071.java': {'after': '58be6c93c4638279130a35c860b95a8bed1d2206c07590452df0abab71dc677d', 'before': 'e7a12bd867aa4f7ddfdfd35a09c21075fde2110fe5964df3f44f104d63c9f20d'}, 'bob-android/src/pl/localagent/ai/BrowserScope072.java': {'after': 'c2267c755619744e19fd1cae79de03809f1b7d395f72cf4e5ae62fbf07f2d7ff', 'before': None}, 'bob-android/src/pl/localagent/ai/MainActivity.java': {'after': 'a4af2dae6221d6abb6fbb8c5f9a8bf1da1d940a61ce2bc714a6585dd0b5ff99c', 'before': 'f3fef6bc94e0a4e65861ef30d0a271cdccb89210cbd90d609bcfc70434c7e05d'}, 'bob-android/src/pl/localagent/ai/NativeBrowserReview070.java': {'after': '9a6ee1164c20da24866b0e8979b005b68b8b6acec77d94a768f39fb050305911', 'before': '0056834627ece65f74152c1bdd2bf7260556be5c9b3a612596d0083f5a9eddd1'}, 'bob-python/browser_review_gui071.py': {'after': '0697b39bf7b2f903ca2e07675080d2fa3dbc19d4935c38e4970a5ddad6caba1e', 'before': '85dd6af0cd1859cfb3f546c705ecbe017f3101e27695d3edaace81d19f3ba98a'}, 'bob-python/gui.py': {'after': '0dbf191a206d5041610aa33bc2f43d74e0b3903612bcf39fbbe7fb5d1afdc005', 'before': '9514d6107a9461c2324ef9e1fdf190b6836a8bbf8b03dabf93611d50e1d39844'}}
def sha(b):return hashlib.sha256(b).hexdigest()
def digest_map(m):return sha((json.dumps(m,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode())
def need(x,m):
 if not x:raise RuntimeError(m)
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],timeout=90)
def apply(dest,hashes):
 baseline={k:v for k,v in hashes.items() if k not in EXPECTED}
 need(len(baseline)==5393 and digest_map(baseline)==BASE_MAP,'whole released product map')
 for p,h in QA_PAYLOAD.items():need(hashes.get(p)==h and sha((dest/p).read_bytes())==h,'QA exact '+p)
 for p,r in DELTA.items():
  target=dest/p;source=dest/'qa-work/browser-scope072/overlay'/p
  need(baseline.get(p)==r['before'] and (sha(target.read_bytes()) if target.exists() else None)==r['before'],'overlay before '+p)
  b=source.read_bytes();need(sha(b)==r['after'],'overlay source '+p);target.write_bytes(b);baseline[p]=sha(target.read_bytes())
 need(len(baseline)==5394 and digest_map(baseline)==OVERLAY_MAP,'whole projected reviewed product map')
 need(all(sha((dest/p).read_bytes())==h for p,h in baseline.items()),'readback projected source mismatch')
 return {'status':'PASS_EXACT_DISPOSABLE_SCOPE_OVERLAY','base':BASE,'base_tree':TREE,'base_files':5393,'base_manifest':BASE_MAP,'projected_files':5394,'projected_manifest':OVERLAY_MAP,'overlay_paths':sorted(DELTA),'qa_only_added':EXPECTED}
if __name__=='__main__':
 repo,dest,head=Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]
 need(os.environ.get('GITHUB_SHA')==head,'head')
 need(git(repo,'rev-parse','HEAD^').decode().strip()==BASE and git(repo,'rev-parse','HEAD^{tree}').decode().strip()!=TREE and git(repo,'rev-parse','HEAD^^{tree}').decode().strip()==TREE,'parent/tree')
 need(git(repo,'diff','--name-status','-z','HEAD^','HEAD')==b''.join(b'A\0'+p.encode()+b'\0' for p in EXPECTED),'exact QA-only additions')
 materializer=git(repo,'cat-file','blob','HEAD^:qa-work/geometry070/materialize_git_tree070.py')
 need(sha(materializer)=='5e2d0303c56c3e80448e76e25361909f332bc3ca4e43e87ca81e62de1e9cf9d4','trusted materializer')
 namespace={'__name__':'materializer'};exec(compile(materializer,'exact-release-materializer','exec'),namespace)
 hashes=namespace['materialize'](repo,dest,head)
 need(set(hashes)==set(EXPECTED)|set(k for k in hashes if k not in EXPECTED),'source set')
 print(json.dumps(apply(dest,hashes),sort_keys=True),flush=True)
