"""Verify and extract exact official native inputs; no model, classes, or GPU accelerator."""
from pathlib import Path
import hashlib, struct, zipfile, urllib.request
ROOT=Path(__file__).resolve().parent
BASE="https://dl.google.com/dl/android/maven2/com/google/ai/edge"
PACKAGES={
"litertlm-android-0.21.0.aar":("litertlm/litertlm-android/0.21.0",9777517,"d1a875b6087d9eacbc9bc08a8e516f3a4165184ab65b0a31cb4dfc22f086650b","liblitertlm_jni.so",{
"arm64-v8a":(10005600,"4180e9a025a2e527d0fa4e3f81a43127e6b3645e4e3f2bd591e0c2efc368d189"),
"x86_64":(11172000,"4c7521e2498a98615cf3719bbf2550ead8cc2f9f3f9bbf6d205fec913a632dd2")}),
"litert-ynnpack-2.5.0.aar":("litert/litert-ynnpack/2.5.0",12255923,"65caeba494f78e7e7181a708eb670a4cd8ac7366b4e136e5f0ffbe1f0ce9aff4","libLiteRt.so",{
"arm64-v8a":(8660792,"266fee9eb93ff340dd92eda0c8f032683653bef89a8c6c47b22b17711ba67e52"),
"x86_64":(12943296,"3e96bf2ffc86788ea123ebecdb00d49c7df96c74342e2b21be7a2a215e2207bf")})}
def check(data,size,sha):
    if len(data)!=size or hashlib.sha256(data).hexdigest()!=sha:
        raise ValueError("Pinned size/hash mismatch")
def main():
    package_dir=ROOT.parent/"packages"
    package_dir.mkdir(exist_ok=True)
    for name,(sub,size,sha,lib,abis) in PACKAGES.items():
        path=package_dir/name
        if not path.exists():
            req=urllib.request.Request(f"{BASE}/{sub}/{name}",headers={"User-Agent":"Bob-native-smoke/1","Accept-Encoding":"identity"})
            with urllib.request.urlopen(req,timeout=60) as response:
                if not response.url.startswith("https://dl.google.com/"):raise ValueError("Unexpected upstream")
                data=response.read(size+1)
            check(data,size,sha); path.write_bytes(data)
        data=path.read_bytes(); check(data,size,sha)
        print(name,size,sha)
        with zipfile.ZipFile(path) as z:
            names=z.namelist()
            if len(names)!=len(set(names)) or z.testzip() is not None:raise ValueError("Invalid archive")
            for abi,(n,digest) in abis.items():
                entry=f"jni/{abi}/{lib}"; native=z.read(entry)
                check(native,n,digest)
                if native[:6]!=b"\x7fELF\x02\x01" or struct.unpack_from("<H",native,18)[0] != {"arm64-v8a":183,"x86_64":62}[abi]:
                    raise ValueError("Wrong ELF ABI")
                dest=ROOT/"build"/"lib"/abi/lib;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(native)
                print(entry,n,digest)
            for license_name in ("LICENSE","THIRD_PARTY_NOTICE.txt"):
                license_data=z.read(license_name)
                p=ROOT/"build"/"licenses"/name/license_name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(license_data)
                print(name,license_name,len(license_data),hashlib.sha256(license_data).hexdigest())
if __name__=="__main__":main()
