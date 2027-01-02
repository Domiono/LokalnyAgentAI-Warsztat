def main():
 import os,sys,tempfile,hashlib,zipfile,io,json,shutil,time
 from pathlib import Path
 sys.path.insert(0,str(Path(os.environ["BOB_SOURCE_ROOT"]).resolve(strict=True)/"bob-python"))
 import reviewed_apk_verify076 as v
 from reviewed_apk_verify076 import docx,calc,timer
 root=Path(os.environ['BOB_VERIFIER_SCRATCH']).resolve(strict=True)
 assert root.is_dir() and not root.is_symlink() and root.name=='bob-apk-proof076-owned'
 scratch=root/'owned-tool-scratch';assert not scratch.exists();scratch.mkdir();tempfile.tempdir=str(scratch)
 SHA=lambda b:hashlib.sha256(b).hexdigest()
 pins={'android':'4566663c3876e022b4fa4ced8c8697c4ab1688267f090114fd92d027b32e619b','aapt2':'1a6a396b9cd071f7040071fdd108718cb98c3c9f4960044f373b288993d19eb7','zipalign':'c5f559e946de5a9e7d58792181db20383b228877812136bc469d97ae00a43b0a','d8':'4097ff9c46c185c6e7214da7fe9b1befb5adeea5cc9ca349270e0249904f9240','signer':'3716d9311e55d2b0918a2fd9d54ba9e406c5f6abeea700b287f11259bc163dec'}
 tc=docx.toolchain();assert tc is not None
 assert all(SHA(tc[k].read_bytes())==h for k,h in pins.items())
 cases=[('docx',docx,docx.source_archive(),lambda s:docx.build_archive()),('calc',calc,calc.source_archive('odleglosc razy stawka plus oplata'),calc.build_archive),('timer',timer,timer.source_archive([{'label':'Pieczenie','seconds':137},{'label':'Odpoczynek','seconds':421}]),timer.build_archive)]
 def anchor(provider,raw,state,src=None):
  return provider.anchor(raw,state) if provider is docx else provider.anchor(raw,state,src)
 def zip_bytes(members):
  out=io.BytesIO()
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
   for k,b in sorted(members.items()):z.writestr(k,b)
  return out.getvalue()
 out=[]
 try:
  for name,provider,source,build in cases:
   start=time.monotonic();src_anchor=anchor(provider,source,'source_ready')
   sr=v.inspect(source,src_anchor,None);assert sr['state']=='source_ready' and sr['source_verified']
   built=build(source);a=anchor(provider,built,'apk_ready',source);assert provider.verified_apk(built,a) is not None
   valid=v.inspect(built,a,tc,rebuild_dex=True)
   print(name,'actual valid',valid['state'],valid['signature_verified'],valid['manifest_verified'],valid['source_dex_verified'],flush=True)
   print(name,'actual bounded manifest proof',json.dumps({'observed':valid.get('manifest_observed'),'predicate_failures':valid.get('manifest_failures')},sort_keys=True),flush=True)
   # Only synthetic own generated package. Repack reviewed contents without signing
   # blocks to verify the historical structural checker does not actually check signature.
   stem=v.PROVIDERS[provider.KIND][1]
   with zipfile.ZipFile(io.BytesIO(built)) as z:outer={n:z.read(n) for n in z.namelist()}
   with zipfile.ZipFile(io.BytesIO(outer[stem+'.apk'])) as z:inner={n:z.read(n) for n in z.namelist() if not n.startswith('META-INF/')}
   unsigned=zip_bytes(inner)
   proof=json.loads(outer['build-proof.json']);proof['apk_sha']=SHA(unsigned)
   invalid=zip_bytes({stem+'.apk':unsigned,stem+'-source.zip':source,'build-proof.json':json.dumps(proof,sort_keys=True).encode()})
   ia=anchor(provider,invalid,'apk_ready',source)
   baseline=provider.verified_apk(invalid,ia) is not None;rejected=v.inspect(invalid,ia,tc,rebuild_dex=True)
   unavailable=v.inspect(built,a,None);assert unavailable['source_verified'] and not unavailable['signature_verified'] and unavailable['state']=='source_ready_apk_unverified'
   assert baseline and rejected['source_verified'] and not rejected['signature_verified'] and rejected['state']=='source_ready_apk_unverified'
   assert valid['signature_verified'] and valid['manifest_verified'] and valid['assets_verified'] and valid['state'] in ('signed_structure_verified','signed_source_dex_verified')
   bad=dict(a,archive_sha='0'*64);assert v.inspect(built,bad,tc)['state']=='hold'
   out.append({'case':name,'source_sha':SHA(source),'source_member_sha':sr['member_sha'],'built_bundle_sha':SHA(built),'built_bundle_bytes':len(built),'valid':valid,'baseline_accepts_synthetic_unsigned':baseline,'unsigned_sha':SHA(unsigned),'candidate_unsigned':{'state':rejected['state'],'signature_verified':rejected['signature_verified']},'unavailable_state':unavailable['state'],'elapsed_seconds':round(time.monotonic()-start,3)})
   print(name,'PASS unsigned baseline accepted / candidate rejected, actual valid SDK verification, source-only/no-tool hold',flush=True)
  finally_dummy=0
 finally:
  # Build helper context owns disposable ephemeral signing key and password, and verifier contexts.
  # Verify all owned temporary children removed before deleting owned scratch directory.
  assert not list(scratch.iterdir()),'scratch not empty; HOLD cleanup'
  scratch.rmdir()
 result={'sdk_pins':pins,'cases':out,'temporary_key_cleanup':not scratch.exists(),'install_attempted':False,'device_tested':False,'actual_signing_test_only':True}
 (root/'proof.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print('PASS exact observed three actual locally compiled/signed synthetic packages and no residual signing scratch',flush=True)
if __name__=="__main__":
 try:main()
 except Exception as e:
  # Never print a subprocess command/exception containing disposable signer password.
  print("HOLD actual verifier/SDK test:",type(e).__name__,flush=True)
  raise SystemExit(1)
