"""Emit exact bounded synthetic JSON bytes, never tensors/weights/logs."""
import base64,hashlib,json,pathlib,sys
r=pathlib.Path(sys.argv[1]);total=0
for name in ['asset-proof.json','guard.json','results/fit-receipt.json','results/semantic-head.json','results/calibration-proof.json','results/final-predictions.json','results/ood-predictions.json','results/timings.json']:
 p=r/name
 if not p.is_file():continue
 assert not p.is_symlink()
 b=p.read_bytes();total+=len(b);assert len(b)<=512*1024 and total<=2*1024*1024
 v=json.loads(b);assert isinstance(v,dict) and v.get('authority') is False
 print('BOB071_ENCODER_PROOF_BEGIN',name,len(b),hashlib.sha256(b).hexdigest())
 enc=base64.b64encode(b).decode()
 for i in range(0,len(enc),160):print(enc[i:i+160])
 print('BOB071_ENCODER_PROOF_END',name)
