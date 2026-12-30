"""Independent QA of a synthetic phone→computer Bob Blender export, no project mutation.

Inputs: the actual Android-exported recipe file, the actual Windows-exported ZIP, and
an explicitly chosen trusted Blender binary. Validates byte-identical transfer via
a separately captured hash. It is not a substitute for the genuine UI transfer.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

MAX = 32 * 1024 * 1024
EXPECTED = [1.3, .55, .83]
HERE = Path(__file__).resolve().parent

def require(cond, reason):
    if not cond:
        raise ValueError(reason)

def inspect_glb(raw):
    magic, version, declared = struct.unpack_from("<4sII", raw)
    require(magic == b"glTF" and version == 2 and declared == len(raw), "GLB header")
    off = 12
    chunks = {}
    while off < len(raw):
        n, kind = struct.unpack_from("<I4s", raw, off); off += 8
        require(n % 4 == 0 and n <= len(raw)-off and kind not in chunks, "GLB chunk")
        chunks[kind] = raw[off:off+n]; off += n
    doc = json.loads(chunks[b"JSON"].decode("utf-8"))
    data = chunks[b"BIN\0"]
    buffers = doc["buffers"]
    require(len(buffers)==1 and "uri" not in buffers[0], "external buffer")
    require(0 <= len(data)-buffers[0]["byteLength"] <= 3, "buffer size")
    views = doc["bufferViews"]; images = doc["images"]; textures = doc["textures"]
    require(bool(images and textures), "missing embedded image")
    for image in images:
        require("uri" not in image and type(image.get("bufferView")) is int, "external image")
        view = views[image["bufferView"]]
        start, length = view.get("byteOffset",0), view["byteLength"]
        require(view["buffer"] == 0 and 0 <= start < start+length <= buffers[0]["byteLength"], "image span")
        sig = data[start:start+12]
        require(sig.startswith(b"\x89PNG\r\n\x1a\n") or sig.startswith(b"\xff\xd8"), "embedded image signature")
    for texture in textures:
        require(type(texture.get("source")) is int and 0 <= texture["source"] < len(images), "texture source")
    used = [m.get("pbrMetallicRoughness",{}).get("baseColorTexture",{}).get("index") for m in doc["materials"]]
    require(any(type(i) is int and 0 <= i < len(textures) for i in used), "no referenced base color texture")
    return {"embedded_images":len(images),"textures":len(textures)}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("recipe", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--android-sha256", required=True)
    parser.add_argument("--blender", required=True, type=Path)
    args = parser.parse_args()
    require(args.recipe.stat().st_size <= 65536, "recipe limit")
    recipe_bytes = args.recipe.read_bytes()
    require(hashlib.sha256(recipe_bytes).hexdigest()==args.android_sha256.lower(), "Android transfer changed")
    recipe = json.loads(recipe_bytes)
    require(recipe["name"]=="bench", "not expected bench")
    require(args.archive.stat().st_size <= MAX, "ZIP size")
    with zipfile.ZipFile(args.archive) as z:
        names = z.namelist()
        require(len(names)==len(set(names)) and all(Path(n).name==n and "/" not in n and "\\" not in n for n in names), "unexpected ZIP path")
        require(sum(i.file_size for i in z.infolist())<=MAX and z.testzip() is None, "ZIP CRC/limit")
        report = json.loads(z.read("report.json"))
        require(report["dimensions_m"]==EXPECTED, "report dimensions")
        validated = json.loads(z.read("validated.json"))["glb_verified"]
        require(isinstance(validated,dict) and validated["tool"]=="glb_metadata" and validated["meshes"]>0 and not validated["external_references"], "report not verified")
        for name in report["texture_files"]:
            require(name in names and z.read(name).startswith(b"\x89PNG\r\n\x1a\n"), "missing exported texture")
        raw = z.read("model.glb")
        evidence = inspect_glb(raw)
        require(z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n"), "missing preview")
    with tempfile.TemporaryDirectory(prefix="bob-bounds-") as directory:
        path = Path(directory)/"verified.glb"; path.write_bytes(raw)
        proc = subprocess.run([str(args.blender.resolve()),"--background","--factory-startup","--disable-autoexec","--python-exit-code","1","--python",str(HERE/"mesh_bounds.py"),"--",str(path)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",timeout=120)
        require(proc.returncode==0, "Blender import failed")
        lines = [x.removeprefix("QA_BOUNDS=") for x in proc.stdout.splitlines() if x.startswith("QA_BOUNDS=")]
        require(len(lines)==1, "Blender geometry measurement absent")
    bounds = json.loads(lines[0])
    require(all(math.isclose(a,b,abs_tol=.01) for a,b in zip(bounds["dimensions_m"],EXPECTED)), f"actual geometry dimensions differ: {bounds}")
    require(abs(bounds["min"][2]) <= .01, "model floats above or penetrates ground")
    print(json.dumps({"recipe_sha256":args.android_sha256,"zip_sha256":hashlib.sha256(args.archive.read_bytes()).hexdigest(),"glb_sha256":hashlib.sha256(raw).hexdigest(),**evidence,**bounds},indent=2))
if __name__=="__main__":
    main()
