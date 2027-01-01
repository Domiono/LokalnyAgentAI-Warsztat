"""One-shot exact released Git tree plus bounded reviewed five-file disposable overlay."""
import hashlib,json,subprocess,sys,os
from pathlib import Path
BASE='062a59974aad5380a763787a4378203ecdc53597'
TREE='2d2b31edbb32e8a44b54549c40dbc2de5eea0214'
BASE_MAP='f94f163af10284ca7c3dcf2ec37432ac65b7268c74d2f658dfffc1938b7b32fa'
OVERLAY_MAP='b3d9e249d2cd18cd525d94ab85c38b27ac5a6a27c7c83c9e9eb5781094a71941'
QA_PAYLOAD={'qa-work/pracus-browser-pin072-QA.txt': 'abccaf59a767ef36d9a6a7c57e085e96c55d1c1442b9264646459082cdf0495b', 'qa-work/browser-pin072/pin_fixture072.py': 'a7988a62b9ad55b3913cce95cfa27503eaf9ca8c2af5cdaefef9a25bfe4af96d', 'qa-work/browser-pin072/inject_pin_ui072.py': 'b8a08dbaf02ffbf36260e4b1cf38e6a08098a2aa9691659c7b41738e0fefa8be', 'qa-work/browser-pin072/BrowserPinRemovalProbe072.java': '9eca4032c205072112aadf5b20280196aca0649fd81286bf9ed9bbd92f77b2a8', 'qa-work/browser-pin072/android_pin_ui072.py': '87eb7c3f6116600a42c3bc003128a7f3d059cc2964d58ece4d7047c6a2dcf030', 'qa-work/browser-pin072/test_pin_removal072.py': '8fffea1771262f769c37b901bab985ed1ad3238a7dddddaadbdc86097bb49a29', 'qa-work/browser-pin072/windows_pin_ui072.py': '6b68c45a95e9c3e727f6cc8b41198522ecfa9db1ca82a25c35b8fe1e2ad74cce', 'qa-work/browser-pin072/overlay/bob-python/browser_review_gui071.py': '3373a4ad38881d9bc85b33c7d80c1b18d120e94723a78e50ab8885e8d5bf0b2d', 'qa-work/browser-pin072/overlay/bob-python/gui.py': '999ddbd6a14de1fb8d64d2a6620feca32eaaeb82554e09859854e125851b68fa', 'qa-work/browser-pin072/overlay/bob-python/visible_browser_review070.py': 'f064d7695fcdc48d37b404e2c745aacbfddb0edac337ecac14542c38cb5bb26d', 'qa-work/browser-pin072/overlay/bob-android/src/pl/localagent/ai/NativeBrowserReview070.java': '91369883379a8b88caec24242ab9dd74ce3a520490b44cf726cdfcd8e497abd5', 'qa-work/browser-pin072/overlay/bob-android/src/pl/localagent/ai/BrowserReviewUi071.java': '5d28a076c5048c3023434c0745f6b739a6ff290e532297e5600307be81d72797'}
EXPECTED=['.github/workflows/bob-browser-pin072-QA.yml', 'qa-work/browser-pin072/BrowserPinRemovalProbe072.java', 'qa-work/browser-pin072/android_pin_ui072.py', 'qa-work/browser-pin072/inject_pin_ui072.py', 'qa-work/browser-pin072/materialize_pin072.py', 'qa-work/browser-pin072/overlay/bob-android/src/pl/localagent/ai/BrowserReviewUi071.java', 'qa-work/browser-pin072/overlay/bob-android/src/pl/localagent/ai/NativeBrowserReview070.java', 'qa-work/browser-pin072/overlay/bob-python/browser_review_gui071.py', 'qa-work/browser-pin072/overlay/bob-python/gui.py', 'qa-work/browser-pin072/overlay/bob-python/visible_browser_review070.py', 'qa-work/browser-pin072/pin_fixture072.py', 'qa-work/browser-pin072/test_pin_removal072.py', 'qa-work/browser-pin072/windows_pin_ui072.py', 'qa-work/pracus-browser-pin072-QA.txt']
DELTA={'bob-android/src/pl/localagent/ai/BrowserReviewUi071.java': {'after': '5d28a076c5048c3023434c0745f6b739a6ff290e532297e5600307be81d72797', 'before': '58be6c93c4638279130a35c860b95a8bed1d2206c07590452df0abab71dc677d'}, 'bob-android/src/pl/localagent/ai/NativeBrowserReview070.java': {'after': '91369883379a8b88caec24242ab9dd74ce3a520490b44cf726cdfcd8e497abd5', 'before': '9a6ee1164c20da24866b0e8979b005b68b8b6acec77d94a768f39fb050305911'}, 'bob-python/browser_review_gui071.py': {'after': '3373a4ad38881d9bc85b33c7d80c1b18d120e94723a78e50ab8885e8d5bf0b2d', 'before': '0697b39bf7b2f903ca2e07675080d2fa3dbc19d4935c38e4970a5ddad6caba1e'}, 'bob-python/gui.py': {'after': '999ddbd6a14de1fb8d64d2a6620feca32eaaeb82554e09859854e125851b68fa', 'before': '0dbf191a206d5041610aa33bc2f43d74e0b3903612bcf39fbbe7fb5d1afdc005'}, 'bob-python/visible_browser_review070.py': {'after': 'f064d7695fcdc48d37b404e2c745aacbfddb0edac337ecac14542c38cb5bb26d', 'before': '464d6367e5d2b5046bc7e63c78a2ef682f1e2016dd9985d1c6f919c06d4970f0'}}
def sha(b):return hashlib.sha256(b).hexdigest()
def digest_map(m):return sha((json.dumps(m,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode())
def need(x,m):
 if not x:raise RuntimeError(m)
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],timeout=90)
def apply(dest,hashes):
 baseline={k:v for k,v in hashes.items() if k not in EXPECTED}
 need(len(baseline)==5395 and digest_map(baseline)==BASE_MAP,'whole released product map')
 for p,h in QA_PAYLOAD.items():need(hashes.get(p)==h and sha((dest/p).read_bytes())==h,'QA exact '+p)
 for p,r in DELTA.items():
  target=dest/p;source=dest/'qa-work/browser-pin072/overlay'/p
  need(baseline.get(p)==r['before'] and (sha(target.read_bytes()) if target.exists() else None)==r['before'],'overlay before '+p)
  b=source.read_bytes();need(sha(b)==r['after'],'overlay source '+p);target.write_bytes(b);baseline[p]=sha(target.read_bytes())
 need(len(baseline)==5395 and digest_map(baseline)==OVERLAY_MAP,'whole projected reviewed product map')
 need(all(sha((dest/p).read_bytes())==h for p,h in baseline.items()),'readback projected source mismatch')
 return {'status':'PASS_EXACT_DISPOSABLE_PIN_OVERLAY','base':BASE,'base_tree':TREE,'base_files':5395,'base_manifest':BASE_MAP,'projected_files':5395,'projected_manifest':OVERLAY_MAP,'overlay_paths':sorted(DELTA),'qa_only_added':EXPECTED}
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
