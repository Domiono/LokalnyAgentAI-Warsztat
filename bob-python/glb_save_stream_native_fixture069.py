import hashlib,io,sys,zipfile
from pathlib import Path
from glb_save_stream_fixture069 import large_bundle
from glb_texture_reduce_fixture065 import parse,pack
root=Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=True)
blob,raw,_=large_bundle();name=hashlib.sha256(blob).hexdigest()+".zip"
(root/name).write_bytes(blob);(root/"expected.glb").write_bytes(raw);(root/"archive-name.txt").write_text(name,encoding="ascii")
# Content-address mismatch with still physically same length; corrupt central metadata.
wrong=bytearray(blob);wrong[-1]^=1
(root/"wrong").mkdir();(root/"wrong"/name).write_bytes(wrong)
# Valid zip CRC but unsupported external GLB image; exact content-addressed file.
d,data=parse(raw);d["images"][0]["uri"]="other.png";bad=pack(d,data)
b=io.BytesIO()
with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:z.writestr("model.glb",bad)
corrupt=b.getvalue();badname=hashlib.sha256(corrupt).hexdigest()+".zip";(root/badname).write_bytes(corrupt);(root/"bad-name.txt").write_text(badname,encoding="ascii")
