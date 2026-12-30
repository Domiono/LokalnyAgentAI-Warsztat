"""Stage the same recipe.json and verified four-map material used on Android. No execution here."""
import hashlib
import io
import re
import struct
import zipfile

from local_blender059 import current, prepare, _read
from material_chat059 import LABELS
from material_jobs import png_bytes, validate
from pbr_verify054 import (_archive, EMPTY as NO_MAPS, READ_ERRORS, MAX_ARCHIVE, MAX_MAP,
                           read_latest)
from program_adapters import safe_path
from recipe_import059 import decode_json, request as import_path, valid_path
from sketch_map059 import Surface
from sketch_preview059 import EMPTY, INVALID, latest, present
from sketch_renderer059 import render


_COMMAND = re.compile(
    r"(?iu)przygotuj\s+(?:mi\s+)?(?:lokalny\s+)?render\s+(?:ostatniego\s+)?szkicu\s+3d"
    r"\s+z\s+(?:(?:ostatnim\s+)?materia[łl]em\s+)?pbr(?:\s+z\s+pliku\s+(.+))?")
HELP = ("Podaj archiwum w wybranym projekcie, np. „Przygotuj render szkicu 3D z PBR z pliku Material-PBR.zip”.")
BAD_MAPS = ("Nie potwierdziłem czterech map PBR. Potrzebuję pełnego archiwum Boba z raportem i zgodnymi brzegami.")
TOO_BIG = ("Do lokalnego renderu z PBR użyj map 256 lub 512 px. "
           "Możesz wpisać „Zmień rozdzielczość ostatniego materiału PBR na 512”.")
SOLID = "Pierwszy materiał tego szkicu nie ma wzoru. Najpierw wybierz powierzchnię z teksturą."
FILENAME = "Material-PBR.zip"


def request(text):
    return import_path(text.rstrip(" .!?"), _COMMAND)


def _pixels(scan, n, channels):
    stride = n*channels
    result = bytearray(stride*n)
    for y in range(n):
        pos = y*(stride+1)+1
        result[y*stride:(y+1)*stride] = scan[pos:pos+stride]
    return result


def decode(raw):
    """Read an untrusted material ZIP in memory. Never extract paths or pass source PNGs to Blender."""
    if not isinstance(raw, bytes) or not 22 <= len(raw) <= MAX_ARCHIVE:
        raise ValueError("Archiwum")
    # Bob writes five fixed names without ZIP comments or multiple volumes.
    # Bound central-directory allocation before asking zipfile to enumerate it.
    signature, disk, first, count, total, size, offset, comment = struct.unpack_from("<4s4H2LH", raw, len(raw)-22)
    if (signature != b"PK\x05\x06" or disk or first or count != 5 or total != 5 or comment
            or not 0 < size <= 4096 or offset+size != len(raw)-22):
        raise ValueError("Katalog archiwum")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = {"report.json", "basecolor.png", "normal.png", "roughness.png", "height.png"}
        if len(z.infolist()) != 5 or {i.orig_filename for i in z.infolist()} != names:
            raise ValueError("Układ archiwum")
        for info in z.infolist():
            limit = 65536 if info.filename == "report.json" else MAX_MAP
            if (not 0 < info.file_size <= limit or info.flag_bits & 1
                    or info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
                raise ValueError("Układ archiwum")
        decode_json(z.read("report.json"), 65536)
        preview = z.read("basecolor.png")
    recipe = {}
    n, _, seams, maps = _archive(raw, preview, True, recipe)
    if seams != 4:
        raise ValueError("Brzegi")
    return validate(recipe), maps


def metadata(blob, material):
    return {"kind": material["kind"], "resolution": material["resolution"],
            "sha256": hashlib.sha256(blob).hexdigest()}


def checked(job, info):
    if (not isinstance(info, dict) or set(info) != {"kind", "resolution", "sha256"}
            or info["kind"] not in LABELS or info["resolution"] not in (256, 512)):
        raise ValueError("Parametry")
    raw = _read(job / FILENAME, MAX_ARCHIVE)
    if hashlib.sha256(raw).hexdigest() != info["sha256"]:
        raise ValueError("Archiwum uległo zmianie.")
    return raw


def inputs(job, info):
    raw = checked(job, info)
    material, maps = decode(raw)
    if metadata(raw, material) != info:
        raise ValueError("Mapy nie odpowiadają opisowi.")
    kind, n = material["kind"], material["resolution"]
    # Base colour and tangent-space normals keep their original bytes. ORM has
    # neutral AO, verified roughness and the same metallic factor as the sketch.
    orm = bytearray(3*n*n)
    orm[0::3] = bytes([255])*(n*n)
    orm[1::3] = _pixels(maps[2], n, 1)
    orm[2::3] = bytes([224 if kind == "metal" else 0])*(n*n)
    return dict(kind=kind, resolution=n, orm=png_bytes(n, n, orm, 3),
                basecolor=png_bytes(n, n, _pixels(maps[0], n, 3), 3),
                normal=png_bytes(n, n, _pixels(maps[1], n, 3), 3))


def plan(chat, path):
    anchor = latest(chat.db)
    if anchor is None:
        return chat.result(EMPTY)
    draft = current(chat, anchor)
    if not draft:
        return chat.result(INVALID)
    recipe = draft["recipe"]
    if recipe["materials"][0]["texture"] == "solid":
        return chat.result(SOLID)
    try:
        if path:
            if not path.lower().endswith(".zip") or not valid_path(path[:-4]+".json"):
                return chat.result(HELP)
            archive = _read(safe_path(chat.s.w.root, path, {".zip"}), MAX_ARCHIVE)
            material, maps = decode(archive)
        else:
            material, stored = {}, []
            record = read_latest(chat.db, retain=True, recipe_out=material, archive_out=stored)
            if record is None:
                return chat.result(NO_MAPS)
            if record[2] != 4:
                return chat.result(BAD_MAPS)
            archive, maps = stored[0], record[3]
            material = validate(material)
        n, kind = material["resolution"], material["kind"]
        if n not in (256, 512):
            return chat.result(TOO_BIG)
        surface = Surface(kind, n, maps)
    except READ_ERRORS:
        return chat.result(BAD_MAPS)
    image = render(recipe, "studio", surface)
    saved, _ = prepare(chat, recipe)
    saved.update(kind="local_blender_pbr", pbr=metadata(archive, material))
    directory = chat.s.creative._job(saved["job"])
    try:
        with (directory / FILENAME).open("xb") as file:
            if file.write(archive) != len(archive):
                raise OSError("Zapis map")
    except OSError:
        return chat.result(BAD_MAPS)
    if not current(chat, saved):
        return chat.result(BAD_MAPS)
    answer = (f"Przygotowałem lokalny wariant 3D z materiałem PBR „{LABELS[kind]}” {n} × {n}. "
              "Blender użyje koloru, normalnych i szorstkości na pierwszej powierzchni. "
              "Mapa wysokości służy do podglądu szkicu. JSON zawiera samą receptę 3D. "
              "Aby rozpocząć render, wskaż zaufany Blender i potwierdź.")
    return present(chat, answer, saved, image)
