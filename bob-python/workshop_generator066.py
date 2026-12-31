"""Only the three known, reviewed generator filenames; exact read-only lookup."""
from natural_chat import fold
WORKFLOWS={"image":("creative/photo.json",".github/workflows/photo.yml"),
           "image_real":("creative/photo.json",".github/workflows/photo-real.yml"),
           "model3d":("creative/recipe.json",".github/workflows/creative.yml")}
SUFFIXES={v[1]:v[1].split("/")[-1] for v in WORKFLOWS.values()}
class Unavailable(ValueError):pass
def status(exc):
    code=getattr(exc,"status",None)
    if code==404:return "GitHub zwrócił HTTP 404 (plik nie istnieje albo dostęp go nie obejmuje)"
    if code==401:return "GitHub nie potwierdził uwierzytelnienia (HTTP 401)"
    if code in (403,429):return "GitHub ograniczył odczyt (HTTP "+str(code)+": uprawnienia lub limit)"
    if type(code) is int:return "GitHub zwrócił HTTP "+str(code)
    return "Nie potwierdzono odpowiedzi GitHub"
def failure(repo,path,reason):
    return "Warsztat "+repo+": "+path+". "+reason+". Nie uruchomiłem generatora."
def request(text):
    t=fold(text).strip().rstrip(" .!?")
    if t in ("sprawdz generator 3d","sprawdz generator 3d w githubie","sprawdz generator modeli 3d"):return "model3d"
    if t in ("sprawdz generator zdjec","sprawdz generator zdjec w githubie","sprawdz generator realistycznych obrazow"):return "image_real"
    if t in ("sprawdz szybki generator zdjec","sprawdz sd-turbo w githubie"):return "image"
    return None
def check(repo,tool):
    path,workflow=WORKFLOWS[tool]
    if repo is None:return "Nie połączono warsztatu GitHub. Nie uruchomiłem generatora."
    try:repo.named_workflow066(workflow)
    except Unavailable as e:return str(e)
    try:repo.read(path)
    except Exception as e:return failure(repo.key,path,status(e)+"; recepta jest niepotwierdzona")
    return "Warsztat "+repo.key+": "+workflow+" jest aktywny; odczyt "+path+" potwierdzony. Nie sprawdzałem prawa zapisu, wykonania ani kosztów. Nie uruchomiłem generatora."
