"""Portable Windows setup, with explicit model download and local folder selection."""
import hashlib, http.client, os, sys, urllib.request, subprocess
from pathlib import Path
from model_profiles import PROFILES, estimated_ram, available_windows_ram
ROOT=Path(__file__).resolve().parent

def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def download_model(target, profile):
    from model_transfer065 import download
    last=[0]
    def progress(total,size):
        if total-last[0]>=50*1024*1024:
            print(f"Model: {total//1024//1024} / {size//1024//1024} MiB",flush=True);last[0]=total
    try:
        return download(target,profile,open_url=urllib.request.urlopen,progress=progress)
    except (OSError,http.client.HTTPException) as exc:
        from model_transfer065 import partial_path
        part=partial_path(target)
        if part.is_file() and not Path(target).exists() and not isinstance(exc,FileExistsError):
            raise OSError(f"Pobieranie nieukończone. Częściowy plik zachowany do wznowienia ({part.stat().st_size} B).") from exc
        raise
def main():
    print("Lokalny Agent AI 0.48 — przenośna wersja Windows")
    if os.name=="nt":
        import ctypes
        try:ctypes.WinDLL("msvcp140.dll")
        except OSError:raise ValueError("Brakuje Microsoft Visual C++ Redistributable x64. Oficjalny instalator: https://aka.ms/vc14/vc_redist.x64.exe")
    print("1: Qwen Coder 3B (2,1 GB; licencja badawcza – tylko testy/ewaluacja)")
    print("2: Qwen Coder 7B (4,68 GB; lepszy w naszych czterech próbach kodowania, wolniejszy)")
    print("3: własny model GGUF")
    print("4: bez modelu tekstowego (obrazy, proste lokalne poprawki, materiały)")
    print("5: Qwen3 4B (2,50 GB; opcjonalny test rozmowy, bez samodzielnych narzędzi modelu)")
    print("6: Bielik 1,5B (1,70 GB; polska rozmowa, szybszy)")
    print("7: Bielik 4,5B (5,06 GB; polska rozmowa, wolniejszy)")
    print("8: Bielik 4,5B Q4 (2,88 GB plik; RAM około 5,4 GiB; konwersja Second State)")
    choice=input("Wybierz model [1–8, Enter=1]: ").strip() or "1"
    if choice not in ("1","2","3","4","5","6","7","8"):raise ValueError("Nieznany wybór.")
    if choice=="4":
        default_project=ROOT/"Projekty";default_project.mkdir(exist_ok=True)
        project_input=input("Folder projektu (Enter = własny pusty folder Projekty): ").strip().strip('"')
        project=Path(project_input).expanduser().resolve(strict=True) if project_input else default_project
        if not project.is_dir():raise ValueError("Wybierz folder.")
        return subprocess.call([sys.executable,str(ROOT/"gui.py"),"--project",str(project),"--port","18080","--photo-only"],cwd=str(ROOT))
    custom=choice=="3"
    profile=None if custom else PROFILES[{"1":"3","2":"7","5":"4","6":"bielik15","7":"bielik45","8":"bielik45q4"}[choice]]
    if custom:
        path=input("Ścieżka do pliku GGUF: ").strip().strip('"')
        if not path:raise ValueError("Wybierz plik GGUF.")
        model=Path(path).expanduser().resolve()
    else:model=ROOT/"models"/profile.filename
    available=available_windows_ram()
    need=estimated_ram(profile.size if profile else model.stat().st_size if model.is_file() else 0)
    if available is not None and available<need:
        print(f"Uwaga: dostępny RAM {available/1024**3:.1f} GiB, zalecane około {need/1024**3:.1f} GiB. To oszacowanie.")
        if input("Kontynuować mimo ryzyka powolnego działania/braku pamięci? [TAK/NIE] ").strip().upper()!="TAK":return 0
    if not model.is_file():
        if custom:raise ValueError("Nie znaleziono wybranego modelu.")
        if input(f"Pobrać lub wznowić bezpłatny {profile.label} ({profile.size/1e9:.2f} GB) z Hugging Face? [TAK/NIE] ").strip().upper()!="TAK":
            print("Model niepobrany. Uruchom ponownie po jego dostarczeniu.");return 0
        import shutil
        from model_transfer065 import remaining_bytes
        if shutil.disk_usage(ROOT).free<remaining_bytes(model,profile.size):raise ValueError("Za mało wolnego miejsca.")
        download_model(model,profile)
    if not custom:
        print("Sprawdzam model (SHA-256)…",flush=True)
        if model.stat().st_size!=profile.size or sha(model)!=profile.sha:raise ValueError("Model ma inną sumę kontrolną. Nie uruchomiono silnika.")
    else:
        with model.open("rb") as f:
            if f.read(4)!=b"GGUF":raise ValueError("To nie jest plik GGUF.")
    if choice in ("5","6","7","8"):
        coder=PROFILES["code4"];coder_path=ROOT/"models"/coder.filename
        larger=PROFILES["7"];larger_path=ROOT/"models"/larger.filename
        use_existing_large=larger_path.is_file() and (available is None or available>=estimated_ram(larger.size))
        if not coder_path.exists() and not use_existing_large:
            if available is not None and available<estimated_ram(coder.size):
                print("Profil kodowania 4B wymaga około 6,2 GiB wolnego RAM-u. Możesz dodać go następnym razem.")
            elif input("Pobrać lub wznowić dodatkowy Qwen3 4B do kodowania (2,50 GB; testowy profil, RAM ok. 6,2 GiB)? [TAK/NIE] ").strip().upper()=="TAK":
                import shutil
                from model_transfer065 import remaining_bytes
                if shutil.disk_usage(ROOT).free<remaining_bytes(coder_path,coder.size):raise ValueError("Za mało wolnego miejsca.")
                download_model(coder_path,coder)
    default_project=ROOT/"Projekty"
    project_input=input("Folder projektu (Enter = własny pusty folder Projekty): ").strip().strip('"')
    project=Path(project_input).expanduser().resolve(strict=True) if project_input else default_project
    if not project_input:project.mkdir(exist_ok=True)
    if not project.is_dir():raise ValueError("Wybierz folder.")
    network=input("Włączyć publiczny odczyt GitHuba przez Internet? [TAK/NIE] ").strip().upper()=="TAK"
    engine=ROOT/"llama"/"llama-server.exe"
    args=[sys.executable,str(ROOT/"launch.py"),"--engine",str(engine),"--model",str(model),"--project",str(project),"--gui"]
    if choice=="5":args.append("--qwen3-chat-preview")
    if network:args.append("--github")
    return subprocess.call(args,cwd=str(ROOT))
if __name__=="__main__":
    try:raise SystemExit(main())
    except (OSError,ValueError) as e:
        print("Nie udało się uruchomić:",e);raise SystemExit(1)
