"""Optional local SD-Turbo integration. No network or model download at inference."""
import hashlib,json,os,re,secrets,struct,subprocess
from pathlib import Path
MODEL_URL="https://huggingface.co/samoudi/sd-turbo-gguf/resolve/main/sd_turbo_q4_0.gguf"
MODEL_SHA="d069ef2b2d3d5c2465662d706c242a1016db56163c109bd7e3008a94cdd00359"
MODEL_SIZE=1847909248
SOURCE="stabilityai/sd-turbo; samoudi/sd-turbo-gguf q4_0; stable-diffusion.cpp b7a74e6 tested profile"
def digest_file(p):
    h=hashlib.sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def validate_photo(prompt,steps,seed):
    if not isinstance(prompt,str) or not 3<=len(prompt)<=1000 or prompt.startswith("-") or any(ord(c)<32 and c not in "\n\t" for c in prompt):raise ValueError("Wpisz opis obrazu (3–1000 znaków).")
    if type(steps) is not int or steps!=4:raise ValueError("Zweryfikowany profil SD-Turbo używa 4 kroków.")
    if type(seed) is not int or not 0<=seed<=2147483647:raise ValueError("Nieprawidłowe ziarno.")
    return {"prompt":prompt,"steps":steps,"seed":seed,"width":512,"height":512}
def verify_model(model):
    p=Path(model).expanduser().resolve(strict=True)
    if not p.is_file() or p.suffix.lower()!=".gguf" or p.stat().st_size!=MODEL_SIZE or digest_file(p)!=MODEL_SHA:raise ValueError("Model musi być zweryfikowanym SD-Turbo Q4 dla tego adaptera.")
    return p
def verify_png(path):
    if not path.is_file() or path.is_symlink() or not 32<path.stat().st_size<8*1024*1024:raise ValueError("Brak prawidłowego obrazu.")
    with path.open("rb") as f:b=f.read(24)
    if b[:8]!=b"\x89PNG\r\n\x1a\n" or b[12:16]!=b"IHDR" or struct.unpack(">II",b[16:24])!=(512,512):raise ValueError("Nieprawidłowy format lub rozdzielczość.")
    return path
class PhotoJobs:
    def __init__(self,root):self.root=Path(root).resolve()
    def prepare(self,prompt,steps,seed):
        p=validate_photo(prompt,steps,seed);self.root.mkdir(parents=True,exist_ok=True)
        jid=secrets.token_hex(12);job=self.root/jid;job.mkdir()
        (job/"photo.json").write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding="utf-8")
        return {"job_id":jid,"request":p,"model":SOURCE,"model_url":MODEL_URL,"model_size":MODEL_SIZE,"model_sha256":MODEL_SHA,"directory":str(job)}
    def _job(self,jid):
        if not isinstance(jid,str) or not re.fullmatch(r"[a-f0-9]{24}",jid):raise ValueError("Nieprawidłowy identyfikator.")
        job=self.root/jid
        if not job.is_dir() or job.is_symlink() or not (job/"photo.json").is_file() or (job/"photo.json").is_symlink():raise ValueError("Zadanie niedostępne.")
        return job
    def request(self, jid, expected_request=None):
        """Read a bounded request once. Confirm the exact approved form before rendering."""
        path = self._job(jid) / "photo.json"
        with path.open("rb") as stream:
            raw = stream.read(8193)
        if not 0 < len(raw) <= 8192:
            raise ValueError("Nieprawidłowy rozmiar zadania obrazu.")
        if expected_request is None:
            value = json.loads(raw.decode("utf-8"))
            return validate_photo(value["prompt"], value["steps"], value["seed"])
        try:
            expected = validate_photo(expected_request["prompt"], expected_request["steps"],
                                      expected_request["seed"])
            text = json.dumps(expected, ensure_ascii=False, indent=2)
            # write_text uses CRLF on Windows. Reject any other change, even
            # duplicate keys or a value that the JSON parser would coerce.
            if expected == expected_request and raw in (text.encode(), text.replace("\n", "\r\n").encode()):
                return expected
        except (ValueError, KeyError, TypeError):
            pass
        raise ValueError("Opis obrazu zmienił się po przygotowaniu. Sprawdź formularz i przygotuj zadanie ponownie.")

    def render(self,jid,engine,model,*,expected_request=None):
        job=self._job(jid)
        v=self.request(jid, expected_request)
        from model_profiles import available_windows_ram
        available=available_windows_ram()
        if available is not None and available<6*1024**3:raise ValueError("Za mało wolnego RAM dla modelu obrazu. Uruchom tryb tylko generowania obrazów i zamknij inne aplikacje.")
        exe=Path(engine).expanduser().resolve(strict=True)
        if not exe.is_file() or exe.name.lower() not in ("sd-cli","sd-cli.exe"):raise ValueError("Wybierz zaufany sd-cli.")
        p=verify_model(model)
        output=job/"image.png"
        if output.exists():raise ValueError("Zadanie już wygenerowane. Utwórz nową kopię.")
        cmd=[str(exe),"-m",str(p),"-p",v["prompt"],"-W","512","-H","512","--steps",str(v["steps"]),"--cfg-scale","1.0","--sampling-method","euler_a","--seed",str(v["seed"]),"-t","4","-o",str(output)]
        with (job/"image.log").open("wb") as log:
            try:result=subprocess.run(cmd,cwd=job,env={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","PASSWORD","API_KEY","SECRET"))},stdout=log,stderr=subprocess.STDOUT,timeout=420)
            except subprocess.TimeoutExpired:raise ValueError("Generator nie zakończył w limicie czasu. Sprawdź log.")
        if result.returncode!=0:raise ValueError("Błąd generatora; sprawdź image.log.")
        verify_png(output)
        report={"image":str(output),"dimensions":[512,512],"steps":v["steps"],"seed":v["seed"],"model":SOURCE,"sha256":digest_file(output),"note":"Wygenerowany obraz AI, nie rzeczywiste zdjęcie."}
        (job/"report.json").write_text(json.dumps(report,indent=2))
        return report
