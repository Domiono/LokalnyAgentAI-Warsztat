"""Follow explicit links between edits of the same draft within the retained conversation."""
import re

import material_chat059
from local_blender059 import current, prepare, revision
from natural_chat import fold
from sketch_edit059 import specification, difference, summary, _same
from sketch_preview059 import EMPTY, INVALID, present, recent
from sketch_renderer059 import render


MISSING = "Nie widzę wcześniejszej wersji tego szkicu 3D w bieżącej rozmowie."
NO_REDO = "Nie ma cofniętej zmiany do ponowienia."
_COMMANDS = {
    "cofnij ostatnia zmiane szkicu 3d": "undo",
    "cofnij zmiane szkicu 3d": "undo",
    "przywroc poprzednia wersje szkicu 3d": "undo",
    "ponow zmiane szkicu 3d": "redo",
    "przywroc cofnieta zmiane szkicu 3d": "redo",
    "porownaj szkic 3d z poprzednia wersja": "diff",
    "co sie zmienilo w szkicu 3d": "diff",
}


def request(text):
    return _COMMANDS.get(" ".join(fold(text).split()).rstrip(" .!?"))


def handle(chat, operation):
    anchors = recent(chat.db)
    active = next(anchors, None)
    if active is None:
        return chat.result(EMPTY)
    draft = current(chat, active)
    key = revision(active)
    if not draft or not key or operation not in {"undo", "redo", "diff"}:
        return chat.result(INVALID)
    redo = operation == "redo"
    field = "next_sketch" if redo else "previous_sketch"
    if field not in active:
        return chat.result(NO_REDO if redo else MISSING)
    target = active[field]
    if not isinstance(target, str) or not re.fullmatch("[0-9a-f]{64}", target):
        return chat.result(INVALID)
    stored = next((a for a in anchors if revision(a) == target), None)
    anchors.close()
    if not stored:
        return chat.result(NO_REDO if redo else MISSING)
    draft2 = current(chat, stored)
    if not draft2 or (redo and stored.get("previous_sketch") != key):
        return chat.result(INVALID)
    from sketch_resize060 import difference as part_difference
    from sketch_surface060 import difference as surface_difference
    from sketch_move061 import difference as move_difference
    from sketch_remove061 import difference as remove_difference
    from sketch_rotate061 import difference as rotate_difference
    from sketch_corners061 import difference as corners_difference
    from sketch_stack_height066 import difference as stack_difference
    try:
        before, after = (draft["recipe"],draft2["recipe"]) if redo else (draft2["recipe"],draft["recipe"])
        # A component addition is a precisely checked single append, not a reconstruction.
        if (before["name"]==after["name"] and _same(before["materials"],after["materials"])
                and len(after["parts"])==len(before["parts"])+1 and _same(before["parts"],after["parts"][:-1])):
            change="Dodano część: "+after["parts"][-1]["name"]+"."
            restored_summary="Części: "+", ".join(p["name"] for p in draft2["recipe"]["parts"])+"."
        elif (change := part_difference(before,after)) is not None or (change := surface_difference(before,after)) is not None or (change := move_difference(before,after)) is not None or (change := remove_difference(before,after)) is not None or (change := rotate_difference(before,after)) is not None or (change := corners_difference(before,after)) is not None or (change := stack_difference(before,after)) is not None:
            restored_summary="Części: "+", ".join(p["name"] for p in draft2["recipe"]["parts"])+"."
        else:
            active_spec = specification(draft["recipe"])
            restored_spec = specification(draft2["recipe"])
            before, after = (active_spec, restored_spec) if redo else (restored_spec, active_spec)
            change = difference(before, after)
            restored_summary=summary(restored_spec)
    except material_chat059.Invalid as error:
        return chat.result(str(error))
    if operation == "diff":
        return chat.result(change)

    # Reuse an unchanged pending job. A finished job already has its own ZIP.
    # Restoring its editable draft must never offer to "recover" that ZIP again.
    restored = dict(stored)
    if draft2.get("recover"):
        fresh, _ = prepare(chat, draft2["recipe"])
        restored.update(fresh)
        if not current(chat, restored) or revision(restored) != target:
            return chat.result(INVALID)
    if not redo:
        restored["next_sketch"] = key
    answer = ("Ponowiłem" if redo else "Cofnąłem") + " zmianę szkicu 3D. " + restored_summary
    return present(chat, answer, restored, render(draft2["recipe"], "studio"))
