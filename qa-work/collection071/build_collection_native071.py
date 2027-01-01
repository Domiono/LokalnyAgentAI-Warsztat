"""PROPOSED disposable emulator input. No release signer, no device access here."""
import os,sys,zipfile,io,json
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path.insert(0,str(H))
import collection_graph071 as g
from heldout071 import CASES
from docx_program069 import toolchain
from app_build069 import build_verified
def main():
 assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1'
 root=Path(sys.argv[1]);root.mkdir(exist_ok=False);tc=toolchain();assert tc is not None
 for i,(_,spec,*_) in enumerate(CASES,1):
  raw=g.source_archive(spec);built=build_verified(raw,g.NAMES,g.package_for(spec),g.KIND,g.STEM,tc)
  with zipfile.ZipFile(io.BytesIO(built)) as z:
   apk=z.read(g.STEM+'.apk');proof=json.loads(z.read('build-proof.json'))
   assert proof['apk_sha']==g.sha(apk) and proof['source_sha']==g.sha(raw) and proof['permissions']==[] and proof['test_key_ephemeral']
   (root/f'case{i}.apk').write_bytes(apk)
   (root/f'case{i}.json').write_text(json.dumps(proof,ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':main()
