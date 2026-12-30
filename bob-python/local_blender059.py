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


def revision(anchor):
    """Include the parent so an edit back to an earlier colour remains a distinct step."""
    digest = anchor.get("digest")
    prior = anchor.get("previous_sketch", "")
    if not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
        return None
    if "previous_sketch" not in anchor:
        return digest
    if not isinstance(prior, str) or not re.fullmatch("[0-9a-f]{64}", prior):
        return None
    return hashlib.sha256((digest+"."+prior).encode("ascii")).hexdigest()


def prepare(chat, recipe):
    job = chat.s.creative.prepare(recipe)
    anchor = {"kind": "local_blender", "job": job["job_id"], "digest": _digest(job["recipe"])}
    return anchor, job["recipe"]


def plan(chat, recipe, description):
    anchor, saved = prepare(chat, recipe)
    answer = (description + " Możesz zapisać receptę JSON lub wskazać zainstalowany Blender "
              "i wyrenderować model tutaj. Nic nie wysyłam do GitHuba.")
    if saved.get("name")=="chair":
        from sketch_renderer059 import render
        from sketch_preview059 import present
        try:image=render(saved,"studio")
        except (ValueError,OSError):pass
        else:
            return present(chat, "Krzesło 3D z oparciem. To lokalny szkic, nie fotorealistyczny render. "+answer, anchor, image)
    return chat.result(answer, anchor=anchor, recipe=saved, tool="model3d")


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
    if not isinstance(anchor, dict) or anchor.get("kind") not in ("local_blender", "local_blender_pbr"):
        return None
    try:
        job = chat.s.creative._job(anchor["job"])
        recipe = validate_recipe(json.loads(_read(job / "recipe.json", 65536).decode("utf-8")))
        if _digest(recipe) != anchor.get("digest"):
            return None
        pending = {"job_id": anchor["job"], "recipe": recipe}
        if anchor["kind"] == "local_blender_pbr":
            import surface_transfer059
            surface_transfer059.checked(job, anchor["pbr"])
            pending["pbr"] = anchor["pbr"]
        output = job / "output"
        if output.is_symlink():
            return None
        if output.exists():
            # A completed file transaction may precede the chat DB commit.
            # Do not re-launch Blender if Bob stopped in that narrow interval.
            receipt = json.loads(_read(output / "receipt.json", 8192))
            if not isinstance(receipt, dict) or receipt.get("recipe") != _digest(_approved(pending)):
                return None
            pending["recover"] = True
        return pending
    except (OSError, KeyError, TypeError, ValueError, RecursionError, OverflowError):
        return None
    return None


def archive(output, report, checksums=None):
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
            if checksums is not None:
                checksums[name] = hashlib.sha256(data).hexdigest()
            z.writestr(name, data)
            if raw.tell() > MAX_ZIP:
                raise ValueError("Archiwum modelu przekracza limit podglądu.")
        z.writestr("validated.json", json.dumps({"glb_verified": report["glb_verified"]}))
    data = raw.getvalue()
    return model_preview(data), data


def _package(output, report, recipe, recover):
    checksums = {}
    packaged = archive(output, report, checksums)
    expected = {"recipe": _digest(recipe), "files": checksums}
    receipt = output / "receipt.json"
    if recover:
        if json.loads(_read(receipt, 8192)) != expected:
            raise ValueError("Pliki modelu zmieniły się po renderowaniu. Nie dołączam ich do rozmowy.")
    else:
        with receipt.open("x", encoding="utf-8") as f:
            json.dump(expected, f, separators=(",", ":"))
    return packaged


def _approved(pending):
    if "pbr" in pending:
        return {"recipe": pending["recipe"], "pbr": pending["pbr"]}
    return pending["recipe"]


def render(state, request):
    pending = current(state.chat, state.chat.last_anchor())
    if not pending or pending["job_id"] != request.get("job_id") or request.get("confirmation") is not True:
        raise ValueError("Zatwierdź aktualną, niezmienioną receptę w rozmowie.")
    job_id = pending["job_id"]
    recipe = pending["recipe"]
    approved = _approved(pending)
    if pending.get("recover") is True:
        if request.get("recover") is not True:
            raise ValueError("Wynik jest na dysku. Otwórz ponownie rozmowę i potwierdź jego odzyskanie.")
        report = state.creative.report(job_id)
        preview, blob = _package(state.creative._job(job_id) / "output", report, approved, True)
        answer = "Odzyskałem sprawdzony model 3D z dysku bez ponownego uruchamiania Blendera."
    else:
        engine = request.get("engine")
        if request.get("recover") is True or not isinstance(engine, str) or not engine.strip():
            raise ValueError("Podaj ścieżkę do zaufanego Blendera.")
        packaged = None

        def verify(output, report):
            nonlocal packaged
            if "pbr" in pending and current(state.chat, state.chat.last_anchor()) != pending:
                raise ValueError("Dane materiału uległy zmianie. Wynik został odrzucony.")
            packaged = _package(output, report, approved, False)

        options = {}
        if "pbr" in pending:
            import surface_transfer059
            options["surface"] = surface_transfer059.inputs(state.creative._job(job_id), pending["pbr"])
        state.creative.render(job_id, engine, expected_recipe=recipe, verify_output=verify, **options)
        preview, blob = packaged
        answer = ("Blender utworzył model lokalnie. Poniżej znajdziesz podgląd i archiwum "
                  "z GLB, BLEND i teksturami.")
    with state.chat.db:
        mid = state.chat.add("assistant", answer, preview, archive=blob, commit=False)
        state.chat.db.execute("INSERT INTO chat_anchors VALUES(?,?)", (mid, local_marker(blob)))
    return {"answer": answer, "history": state.chat.history(), "proposals": state.proposals()}
