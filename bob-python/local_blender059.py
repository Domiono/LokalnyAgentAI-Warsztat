"""Approved local Blender job from chat. Recipe data never chooses an executable."""
import hashlib
import io
import json
import re
import zipfile

from artifact_model import model_preview
from artifact_photo import MAX_ZIP
from creative_recipe import validate_recipe
from model_reopen054 import local_marker


def _digest(recipe):
    return hashlib.sha256(json.dumps(recipe, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def plan(chat, recipe, description):
    job = chat.s.creative.prepare(recipe)
    anchor = {"kind": "local_blender", "job": job["job_id"], "digest": _digest(job["recipe"])}
    answer = (description + " Możesz zapisać receptę JSON lub wskazać zainstalowany Blender "
              "i wyrenderować model tutaj. Nic nie wysyłam do GitHuba.")
    return chat.result(answer, anchor=anchor, recipe=job["recipe"], tool="model3d")


def _read(path, limit):
    if path.is_symlink() or not path.is_file() or not 1 <= path.stat().st_size <= limit:
        raise ValueError("Brak prawidłowego pliku Blendera.")
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    if not 1 <= len(raw) <= limit:
        raise ValueError("Przekroczony limit wielkości pliku.")
    return raw


def current(chat, anchor):
    """Expose the current, unchanged job only to the local UI."""
    if not isinstance(anchor, dict) or anchor.get("kind") != "local_blender":
        return None
    try:
        job = chat.s.creative._job(anchor["job"])
        if (job / "output").exists():
            return None
        recipe = validate_recipe(json.loads(_read(job / "recipe.json", 65536).decode("utf-8")))
        if _digest(recipe) == anchor.get("digest"):
            return {"job_id": anchor["job"], "recipe": recipe}
    except (OSError, KeyError, TypeError, ValueError, RecursionError, OverflowError):
        return None
    return None


def archive(output, report):
    """Package verified renderer files only, never local paths, command logs or input."""
    if output.is_symlink() or not output.is_dir():
        raise ValueError("Brak katalogu wynikowego.")
    include = ("model.glb", "model.blend", "preview.png", "report.json")
    textures = report.get("texture_files")
    if (not isinstance(textures, list) or len(textures) > 24 or
            not all(isinstance(s, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,36}_(?:basecolor|normal|orm)\.png", s)
                    for s in textures) or len(set(textures)) != len(textures)):
        raise ValueError("Nieoczekiwane tekstury w raporcie Blendera.")
    raw = io.BytesIO()
    remaining = 32 * 1024 * 1024
    with zipfile.ZipFile(raw, "w", zipfile.ZIP_DEFLATED) as z:
        for name in (*include, *textures):
            data = _read(output / name, remaining)
            remaining -= len(data)
            z.writestr(name, data)
            if raw.tell() > MAX_ZIP:
                raise ValueError("Archiwum modelu przekracza limit podglądu.")
        z.writestr("validated.json", json.dumps({"glb_verified": report["glb_verified"]}))
    data = raw.getvalue()
    return model_preview(data), data


def render(state, request):
    pending = current(state.chat, state.chat.last_anchor())
    if not pending or pending["job_id"] != request.get("job_id") or request.get("confirmation") is not True:
        raise ValueError("Zatwierdź aktualną, niezmienioną receptę w rozmowie.")
    engine = request.get("engine")
    if not isinstance(engine, str) or not engine.strip():
        raise ValueError("Podaj ścieżkę do zaufanego Blendera.")
    report = state.creative.render(pending["job_id"], engine)
    output = state.creative._job(pending["job_id"]) / "output"
    preview, blob = archive(output, report)
    answer = "Blender utworzył model lokalnie. Poniżej znajdziesz podgląd i archiwum z GLB, BLEND i teksturami."
    with state.chat.db:
        mid = state.chat.add("assistant", answer, preview, archive=blob, commit=False)
        state.chat.db.execute("INSERT INTO chat_anchors VALUES(?,?)", (mid, local_marker(blob)))
    return {"answer": answer, "history": state.chat.history(), "proposals": state.proposals()}
