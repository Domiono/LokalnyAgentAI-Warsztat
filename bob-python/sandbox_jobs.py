"""Generate explicit offline Windows Sandbox jobs without running host project code.
Host input files are read-only snapshots, output is a fresh limited result folder.
"""
import hashlib, json, os, re, secrets, shutil, stat, xml.etree.ElementTree as ET
from pathlib import Path
from program_adapters import safe_path, scan

ALLOWED={".py",".json",".txt",".toml",".cfg",".ini",".csv"}
MAX_FILES=300
MAX_TOTAL=12*1024*1024

def hash_file(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def plain_file(path):
    path=Path(path)
    if path.is_symlink() or not path.is_file() or getattr(path.lstat(),"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400):
        raise ValueError("Oczekiwano zwykłego pliku.")
    return path

RUNNER=r"""$ErrorActionPreference = 'Stop'
$root='C:\AgentRun'
$input='C:\AgentInput'
$output='C:\AgentOutput'
$manifest=Get-Content (Join-Path $input 'manifest.json') -Raw | ConvertFrom-Json
function TailUtf8($path) {
  if (-not (Test-Path -LiteralPath $path)) { return '' }
  $f=[IO.File]::OpenRead($path)
  try {
    $len=[int][Math]::Min(16000,$f.Length)
    [void]$f.Seek(-$len,[IO.SeekOrigin]::End)
    $buf=New-Object byte[] $len
    $n=$f.Read($buf,0,$len)
    return [Text.Encoding]::UTF8.GetString($buf,0,$n)
  } finally { $f.Dispose() }
}
$result=[ordered]@{job_id=$manifest.job_id; snapshot_sha=$manifest.snapshot_sha; status='error'; exit_code=$null; stdout=''; stderr=''}
try {
  New-Item -ItemType Directory -Force $root | Out-Null
  Copy-Item (Join-Path $input 'project') $root -Recurse
  Copy-Item (Join-Path $input 'python') $root -Recurse
  Copy-Item (Join-Path $input 'unittest_runner.py') $root
  $proj=Join-Path $root 'project'
  $python=Join-Path $root 'python\python.exe'
  $stdout=Join-Path $root 'stdout.txt';$stderr=Join-Path $root 'stderr.txt'
  $args=@('-I',(Join-Path $root 'unittest_runner.py'),$proj,$manifest.test_folder)
  $p=Start-Process -FilePath $python -ArgumentList $args -WorkingDirectory $proj -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
  if ($p.WaitForExit(120000)) {
     $result.exit_code=$p.ExitCode
     if ($p.ExitCode -eq 0) { $result.status='success' } else {$result.status='failure'}
  } else {
    & taskkill.exe /PID $p.Id /T /F | Out-Null
    $result.status='timeout'
  }
  $result.stdout=TailUtf8 $stdout
  $result.stderr=TailUtf8 $stderr
} catch {$result.stderr=$_.Exception.Message}
$result | ConvertTo-Json -Compress | Set-Content -LiteralPath (Join-Path $output 'result.json') -Encoding UTF8
Write-Host "Status: $($result.status). Wynik zapisano w folderze AgentOutput."
Read-Host "Zamknij okno i Windows Sandbox; w agencie wybierz Odczytaj wynik"
"""
GODOT_RUNNER=r"""$ErrorActionPreference = 'Stop'
$root='C:\AgentRun';$input='C:\AgentInput';$output='C:\AgentOutput'
$manifest=Get-Content (Join-Path $input 'manifest.json') -Raw | ConvertFrom-Json
function TailUtf8($path) {
  if (-not (Test-Path -LiteralPath $path)) { return '' }
  $f=[IO.File]::OpenRead($path);try{$len=[int][Math]::Min(16000,$f.Length);[void]$f.Seek(-$len,[IO.SeekOrigin]::End);$buf=New-Object byte[] $len;$n=$f.Read($buf,0,$len);return [Text.Encoding]::UTF8.GetString($buf,0,$n)}finally{$f.Dispose()}
}
$result=[ordered]@{job_id=$manifest.job_id;snapshot_sha=$manifest.snapshot_sha;status='error';exit_code=$null;stdout='';stderr=''}
try{
 New-Item -ItemType Directory -Force $root|Out-Null
 Copy-Item (Join-Path $input 'project') $root -Recurse
 Copy-Item (Join-Path $input 'godot.exe') $root
 $proj=Join-Path $root 'project';$exe=Join-Path $root 'godot.exe'
 $stdout=Join-Path $root 'stdout.txt';$stderr=Join-Path $root 'stderr.txt'
 $args=@('--headless','--path',$proj,'--check-only','--script',('res://'+$manifest.script))
 $p=Start-Process -FilePath $exe -ArgumentList $args -WorkingDirectory $proj -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
 if($p.WaitForExit(120000)){$result.exit_code=$p.ExitCode;if($p.ExitCode -eq 0){$result.status='success'}else{$result.status='failure'}}else{& taskkill.exe /PID $p.Id /T /F | Out-Null;$result.status='timeout'}
 $result.stdout=TailUtf8 $stdout;$result.stderr=TailUtf8 $stderr
} catch {$result.stderr=$_.Exception.Message}
$result|ConvertTo-Json -Compress|Set-Content -LiteralPath (Join-Path $output 'result.json') -Encoding UTF8
Write-Host "Status: $($result.status). Sprawdzono tylko parsowanie GDScript."
Read-Host "Zamknij okno i Sandbox, a następnie odczytaj wynik w agencie"
"""
def make_wsb(input_dir,output_dir,command=r"powershell.exe -NoProfile -File C:\AgentInput\run.ps1"):
    cfg=ET.Element("Configuration")
    for tag in ("Networking","VGpu","ClipboardRedirection","AudioInput","VideoInput","PrinterRedirection"):
        ET.SubElement(cfg,tag).text="Disable"
    ET.SubElement(cfg,"ProtectedClient").text="Enable"
    maps=ET.SubElement(cfg,"MappedFolders")
    for folder,guest,readonly in ((input_dir,r"C:\AgentInput","true"),(output_dir,r"C:\AgentOutput","false")):
        m=ET.SubElement(maps,"MappedFolder");ET.SubElement(m,"HostFolder").text=str(folder);ET.SubElement(m,"SandboxFolder").text=guest;ET.SubElement(m,"ReadOnly").text=readonly
    ET.SubElement(ET.SubElement(cfg,"LogonCommand"),"Command").text=command
    return ET.tostring(cfg,encoding="utf-8",xml_declaration=True)

class SandboxJobs:
    """Host methods only copy, generate config, and read bounded result text. No process execution."""
    def __init__(self,jobs_root,python_root):
        self.root=Path(jobs_root).resolve()
        self.runtime=Path(python_root).resolve()
    def prepare_python(self,project):
        project=Path(project).resolve(strict=True)
        if not (self.runtime/"python.exe").is_file():raise ValueError("Potrzebna dołączona wersja Windows z lokalnym Pythonem.")
        files,limited=scan(project,MAX_FILES+1)
        if limited or len(files)>MAX_FILES:raise ValueError("Za duży projekt; wybierz minimalną kopię modułu testowego.")
        selected=[];total=0
        for rel in files:
            if Path(rel).suffix.lower() not in ALLOWED:continue
            p=plain_file(safe_path(project,rel,ALLOWED));total+=p.stat().st_size
            if total>MAX_TOTAL:raise ValueError("Przekroczony limit tekstowej kopii testowej.")
            selected.append((rel,p))
        # refuse running tests when there is no discoverable test file
        test_folder="tests" if any(rel.startswith("tests/") and Path(rel).name.startswith("test_") and Path(rel).suffix==".py" for rel,_ in selected) else "."
        if not any(Path(rel).name.startswith("test_") and Path(rel).suffix==".py" for rel,_ in selected):raise ValueError("Brak plików test_*.py. Najpierw przygotuj testy unittest.")
        jid=secrets.token_hex(12);job=self.root/jid
        if job.is_relative_to(project):raise ValueError("Katalog zadań musi leżeć poza projektem.")
        inp=job/"input";out=job/"output";dest=inp/"project"
        dest.mkdir(parents=True,exist_ok=False);out.mkdir()
        entries=[]
        for rel,src in selected:
            dst=dest/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
            entries.append({"path":rel,"sha256":hash_file(dst),"size":dst.stat().st_size})
        # The portable runtime is included only from the known app distribution.
        py=inp/"python";py.mkdir()
        for src in self.runtime.iterdir():
            if src.is_file() and src.suffix.lower() in {".exe",".dll",".pyd",".zip","._pth",".txt"}:
                plain_file(src);shutil.copy2(src,py/src.name)
        if not (py/"python.exe").is_file():raise ValueError("Brak środowiska Python.")
        snapshot=hashlib.sha256(json.dumps(entries,sort_keys=True,separators=(",",":")).encode()).hexdigest()
        manifest={"job_id":jid,"kind":"python_unittest","snapshot_sha":snapshot,"test_folder":test_folder,"files":entries}
        (inp/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
        (inp/"run.ps1").write_text(RUNNER,encoding="utf-8")
        shutil.copy2(Path(__file__).with_name("unittest_runner.py"),inp/"unittest_runner.py")
        (job/"test.wsb").write_bytes(make_wsb(inp,out))
        return {"job_id":jid,"wsb":str(job/"test.wsb"),"snapshot_sha":snapshot,"files":len(entries),"note":"Wygenerowano kopię; nie uruchomiono kodu. Windows Sandbox Pro/Enterprise/Education musi być dostępny. Otwórz test.wsb świadomie. Sieć wyłączona, wejście tylko do odczytu, wyjście osobny pusty katalog."}
    def prepare_godot(self,project,script,engine):
        project=Path(project).resolve(strict=True)
        if not isinstance(script,str) or not re.fullmatch(r"[A-Za-z0-9_./-]{1,250}\.gd",script):raise ValueError("Wybierz względną ścieżkę GDScript bez spacji.")
        safe_path(project,script,{".gd"});safe_path(project,"project.godot",{".godot"})
        runtime=plain_file(Path(engine).expanduser())
        if runtime.suffix.lower()!=".exe" or runtime.stat().st_size>500*1024*1024:raise ValueError("Wybierz zaufany przenośny plik Godot .exe.")
        with runtime.open("rb") as f:
            if f.read(2)!=b"MZ":raise ValueError("Nieprawidłowy plik wykonywalny Windows.")
        files,limited=scan(project,MAX_FILES+1)
        if limited or len(files)>MAX_FILES:raise ValueError("Wybierz małą wydzieloną kopię projektu, nie całą dużą grę.")
        allowed={".godot",".gd",".tscn",".tres",".gdshader",".json",".txt"}
        selected=[];total=0
        for rel in files:
            if Path(rel).suffix.lower() not in allowed:continue
            pp=plain_file(safe_path(project,rel,allowed));total+=pp.stat().st_size
            if total>MAX_TOTAL:raise ValueError("Za duży tekstowy projekt.")
            selected.append((rel,pp))
        jid=secrets.token_hex(12);job=self.root/jid
        if job.is_relative_to(project):raise ValueError("Katalog zadania musi być poza projektem.")
        inp=job/"input";out=job/"output";dest=inp/"project";dest.mkdir(parents=True,exist_ok=False);out.mkdir()
        entries=[]
        for rel,src in selected:
            dst=dest/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);entries.append({"path":rel,"sha256":hash_file(dst),"size":dst.stat().st_size})
        shutil.copy2(runtime,inp/"godot.exe")
        snapshot=hashlib.sha256(json.dumps(entries,sort_keys=True,separators=(",",":")).encode()).hexdigest()
        manifest={"job_id":jid,"kind":"godot_check_only","script":script,"snapshot_sha":snapshot,"files":entries,"engine_sha":hash_file(inp/"godot.exe")}
        (inp/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
        (inp/"run.ps1").write_text(GODOT_RUNNER,encoding="utf-8")
        (job/"test.wsb").write_bytes(make_wsb(inp,out))
        return {"job_id":jid,"wsb":str(job/"test.wsb"),"snapshot_sha":snapshot,"files":len(entries),"note":"Kopia testowa GDScript. Godot uruchomi tylko --check-only wewnątrz Windows Sandbox; nie uruchamiano sceny ani aplikacji na hoście. Tekstowa kopia może wymagać brakujących zasobów."}
    def read_result(self,job_id):
        if not isinstance(job_id,str) or not re.fullmatch(r"[a-f0-9]{24}",job_id):raise ValueError("Nieprawidłowy ID zadania.")
        job=self.root/job_id
        for path in (job,job/"input",job/"output"):
            if path.is_symlink() or getattr(path.lstat(),"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400):raise ValueError("Niedozwolony punkt ponownej analizy.")
        meta=plain_file(job/"input"/"manifest.json")
        result=plain_file(job/"output"/"result.json")
        if result.stat().st_size>100_000 or meta.stat().st_size>300_000:raise ValueError("Raport zbyt duży.")
        m=json.loads(meta.read_text(encoding="utf-8"));r=json.loads(result.read_text(encoding="utf-8-sig"))
        if r.get("job_id")!=job_id or r.get("snapshot_sha")!=m.get("snapshot_sha") or r.get("status") not in {"success","failure","timeout","error"}:raise ValueError("Niezgodny raport.")
        if r["status"]=="success" and r.get("exit_code")!=0:raise ValueError("Niezgodny kod zakończenia.")
        tail=str(r.get("stdout",""))+"\n"+str(r.get("stderr",""))
        counts=re.findall(r"Ran ([0-9]+) tests? in",tail)
        n=int(counts[-1]) if counts else 0
        result={k:r.get(k) for k in ("job_id","snapshot_sha","status","exit_code","stdout","stderr")}
        result["tests_reported"]=n
        result["note"]="Raport z wydzielonej sesji; nie jest kryptograficznym dowodem zaufania do testowanego kodu."
        result["kind"]=m.get("kind","python_unittest")
        if result["kind"]=="godot_check_only":
            if r["status"]=="success" and ("SCRIPT ERROR" in tail or "Parse Error" in tail):result["status"]="failure"
            result["note"]+=" Sprawdzano parsowanie, nie działanie gry."
        elif r["status"]=="success" and n==0:result["status"]="no_tests_verified"
        return result
