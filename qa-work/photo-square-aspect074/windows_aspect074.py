"""Actual loopback Windows browser tools UI; exact baseline bytes in same Python runtime."""
import os,sys,json,subprocess,tempfile,urllib.request,urllib.error,importlib.util,shutil
from pathlib import Path
from common074 import CASES,NAMES,make,verify,sha
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[2]/'bob-python';OUT=Path(os.environ['BOB_ASPECT074_PROOF']);assert OUT.is_dir()
SERVER=r'''
import os
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel,serve
root=Path(os.environ["BOB_QA_ROOT"]);s=State(Workspace(root),Memory(str(root/"memory.sqlite")),PhotoOnlyModel());s.materials.root=root/"mat"
serve(s,no_browser=True)
'''
assert os.getenv('BOB_ASPECT074_REVIEWED_NATIVE_GATE')=='1'
def run():
 with tempfile.TemporaryDirectory() as td:
  d=Path(td);env={**os.environ,'HOME':td,'USERPROFILE':td,'BOB_QA_ROOT':td};paths={}
  for case in CASES:
   p=d/(case['name']+'.png');paths[case['name']]=(p,make(case,p))
  proc=subprocess.Popen([sys.executable,'-c',SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  try:
   line=proc.stdout.readline().strip();url=line.split('adres: ',1)[1]
   assert url.startswith('http://127.0.0.1:') and '#' in url
   base,token=url.split('#',1);assert token and len(token)>20
   result=[];dialogs=[]
   with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':1000,'height':920});page.goto(url);expect.set_options(timeout=120000)
    def confirm(dialog):
     msg=dialog.message
     if dialog.type=='confirm' and 'centralnego kwadratu bez rozciągania' in msg and 'część kadru może zostać pominięta' in msg:
      dialogs.append(msg);dialog.accept()
     elif dialog.type=='confirm' and msg=='Zakończyć lokalną sesję?':dialog.accept()
     else:dialog.dismiss();raise AssertionError('unexpected actual confirmation')
    page.on('dialog',confirm);page.locator('#tools-toggle').click()
    values=page.locator('#material-size option').evaluate_all('(nodes)=>nodes.map(n=>n.value)');assert values==['256','512','1024']
    page.locator('#material-size').select_option('256')
    def published():return sorted(p.relative_to(d/'mat').as_posix()for p in (d/'mat').glob('*/output/report.json')) if (d/'mat').exists() else []
    for case in CASES:
     source,raw=paths[case['name']];prev=page.locator('#material-result').text_content();before=published()
     page.locator('#material-source').fill(str(source));page.locator('#material-from-photo').click()
     if case.get('negative'):
      expect(page.locator('#status')).to_contain_text('nieprzezroczysta')
      assert page.locator('#material-result').text_content()==prev and published()==before and source.read_bytes()==raw
      result.append({'case':case['name'],'held':True,'previous_material_unchanged':True,'source_sha256':sha(raw)})
     else:
      expect(page.locator('#material-result')).to_contain_text(case['source_sha256']);report=json.loads(page.locator('#material-result').text_content())
      output=Path(report['directory']).resolve();assert output.is_relative_to((d/'mat').resolve()) and len(published())==len(before)+1
      maps={n:(output/n).read_bytes()for n in NAMES};checked=verify(case,maps,'windows')
      expect(page.locator('#material-image')).to_be_visible()
      page.wait_for_function("document.querySelector('#material-image').naturalWidth===256 && document.querySelector('#material-image').naturalHeight===256")
      assert source.read_bytes()==raw
      if case['name']=='square-disk':
       legacy=Path(os.environ['BOB_ASPECT074_BASELINE_PY']);assert sha(legacy.read_bytes())=='d04ca922b2b62f3eeee9ca11a43ead53cd33cc58704327cbc6891c1da584874c'
       spec=importlib.util.spec_from_file_location('legacy_aspect074',legacy);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
       baseline=d/'square-baseline';module.generate_from_image(source,baseline,256,.8,1.5)
       assert all((baseline/n).read_bytes()==maps[n]for n in NAMES);checked['same_runtime_square_baseline_exact_bytes']=True
      checked['source_immutable']=True;checked['actual_ui_disclosure']=True;result.append(checked)
      page.screenshot(path=str(OUT/('aspect074-'+case['name']+'.png')))
     (OUT/'aspect074-cases.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    assert len(result)==7 and len(dialogs)==7 and len(published())==6
    # Explicit invalid non-square shape via authenticated local service (UI exposes square choices only).
    prev=published();source,raw=paths['landscape-disk'];payload=json.dumps({'source':str(source),'resolution':[256,512],'roughness':.8,'strength':1.5}).encode()
    req=urllib.request.Request(base+'api/material_from_photo',data=payload,headers={'Content-Type':'application/json','X-Agent-Token':token},method='POST')
    try:urllib.request.urlopen(req,timeout=20)
    except urllib.error.HTTPError as e:assert e.code==400 and '256' in json.loads(e.read())['error']
    else:raise AssertionError('non-square request accepted')
    assert published()==prev and source.read_bytes()==raw
    for p,b in paths.values():assert p.read_bytes()==b
    (OUT/'aspect074-negative.json').write_text(json.dumps({'rectangular_api_held':True,'actual_ui_square_choices':values,'source_immutable':True,'all_published_unchanged':True,'confirmations':len(dialogs)},sort_keys=True)+'\n')
    page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');browser.close()
   proc.communicate(timeout=20);assert proc.returncode==0
   print('PASS ASPECT074 actual Windows Chromium six exact map sets, same-runtime square baseline bytes, crop disclosure, partial alpha and non-square held')
  finally:
   if proc.poll() is None:
    proc.terminate()
    try:proc.communicate(timeout=10)
    except subprocess.TimeoutExpired:proc.kill();proc.communicate(timeout=10)
   assert proc.poll() is not None
if __name__=='__main__':run()
