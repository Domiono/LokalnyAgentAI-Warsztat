"""Remote high-quality, text-to-image profile; compatible with v0.7 photo.json."""
import hashlib
import json
import os
import struct
import subprocess
import sys
import time
from pathlib import Path

MODEL_FILES = {
    "dit.gguf": "14b375ab4f226bc5378f68f37e899ef3c2242b8541e61e2bc1aff40976086fbd",
    "qwen.gguf": "3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597",
    "ae.safetensors": "afc8e28272cd15db3919bacdb6918ce9c1ed22e96cb12c4d5ed0fba823529e38",
}
PRESETS = {
    "portrait": "Candid close-up photograph of a fictional adult woman with brown hair, natural skin texture and subtle freckles, simple gray sweater, outdoors in soft overcast daylight, authentic human expression, 85mm portrait lens, realistic fine detail, unretouched editorial photography.",
    "street": "Documentary street photograph of an ordinary coastal Polish town, weathered pale brick buildings, cobblestone sidewalks, a few parked automobiles, sunlit trees after rain, natural light and realistic reflections, eye-level 35mm lens, authentic materials, no logos.",
}
def request(path, preset="recipe"):
    p = Path(path)
    if p.stat().st_size > 8192: raise ValueError("Too large")
    obj = json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(obj, dict) or set(obj) != {"prompt","steps","seed","width","height"}:
        raise ValueError("Expected standard 0.7 photo recipe")
    if type(obj["steps"]) is not int or obj["steps"] != 4 or obj["width"] != 512 or obj["height"] != 512:
        raise ValueError("Invalid 0.7 recipe profile")
    prompt, seed = obj["prompt"], obj["seed"]
    if not isinstance(prompt,str) or not 3 <= len(prompt) <= 1000 or prompt.startswith("-") or any(ord(c)<32 and c not in "\n\t" for c in prompt):
        raise ValueError("Invalid prompt")
    if type(seed) is not int or not 0 <= seed <= 2**31 - 1: raise ValueError("Invalid seed")
    if preset != "recipe":
        if preset not in PRESETS: raise ValueError("Invalid preset")
        prompt = PRESETS[preset]
    return {"prompt":prompt, "seed":seed, "width":512, "height":512, "steps":8,
            "style":"Natural, realistic photography, authentic materials and light, plausible camera exposure."}
def hash_file(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def render(recipe, engine, weights, output, preset="recipe"):
    v = request(recipe,preset)
    engine, weights, output = Path(engine).resolve(strict=True), Path(weights).resolve(strict=True), Path(output).resolve()
    if not engine.is_file() or engine.name not in ("sd-cli","sd-cli.exe"): raise ValueError("Unexpected engine")
    for name,expected in MODEL_FILES.items():
        p=weights/name
        if p.is_symlink() or not p.is_file() or hash_file(p)!=expected: raise ValueError("Unverified model file: "+name)
    output.mkdir(parents=True,exist_ok=False)
    img=output/"image.png"
    cmd=[str(engine),"--diffusion-model",str(weights/"dit.gguf"),"--llm",str(weights/"qwen.gguf"),
         "--vae",str(weights/"ae.safetensors"),"-p",v["prompt"]+"\n"+v["style"],"-W",str(v["width"]),"-H",str(v["height"]),
         "--steps","8","--cfg-scale","1.0","--diffusion-fa","--vae-tiling","--seed",str(v["seed"]),
         "--threads","4","--output",str(img)]
    env={k:val for k,val in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","PASSWORD","API_KEY","SECRET","CREDENTIAL"))}
    start=time.monotonic()
    subprocess.run(cmd, check=True, env=env, timeout=1320)
    with img.open("rb") as f: h=f.read(24)
    if h[:8]!=b"\x89PNG\r\n\x1a\n" or h[12:16]!=b"IHDR" or struct.unpack(">II",h[16:24])!=(v["width"],v["height"]) or not 64<img.stat().st_size<16*1024*1024:
        raise ValueError("Invalid image result")
    report={"profile":"Z-Image-Turbo Q4_K + Qwen3 4B Q4_K_M","model":"Tongyi-MAI/Z-Image-Turbo","license":"Apache-2.0","request":v,"preset":preset,
            "engine":"stable-diffusion.cpp b7a74e6","seconds":round(time.monotonic()-start,3),"sha256":hash_file(img),
            "image":"image.png","note":"AI-generated illustration; not an authentic photograph."}
    (output/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":
    if len(sys.argv)!=6: raise SystemExit("recipe engine weights output preset")
    render(*sys.argv[1:])
