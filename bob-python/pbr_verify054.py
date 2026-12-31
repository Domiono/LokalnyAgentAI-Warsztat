"""Read and validate one saved local material. Never regenerate missing data."""
import io
import json
import struct
import zipfile
import zlib

from natural_chat import fold
from png_info052 import header

NAMES = ("basecolor.png", "normal.png", "roughness.png", "height.png")
MAX_MAP = 6 * 1024 * 1024
MAX_ARCHIVE = 8 * 1024 * 1024
INVALID = "Nie potwierdziłem kompletności lub integralności ostatnich map PBR. Nie wygenerowałem nowych."
EMPTY = "Nie ma zapisanego materiału PBR do sprawdzenia w bieżącej historii."
READ_ERRORS = (ValueError, TypeError, AttributeError, OSError, zipfile.BadZipFile, RuntimeError,
               zlib.error, RecursionError, OverflowError, EOFError)


def requested(text):
    return fold(text).rstrip(" ?!.") in (
        "sprawdz ostatni material pbr", "sprawdz zapisane mapy pbr", "zweryfikuj ostatnia teksture pbr")


def _scan(raw, n, channels):
    """Retain the zero-filter byte on each row to avoid another full image copy."""
    if (n not in (256, 512, 1024) or channels not in (1, 3) or not 0 < len(raw) <= MAX_MAP
            or header(raw[:33]) != (n, n, 8, 2 if channels == 3 else 0) or raw[28] != 0):
        raise ValueError("Format mapy")
    pos = 33
    data = memoryview(raw)
    compressed = bytearray()
    while pos + 12 <= len(data):
        size, kind = struct.unpack_from(">I4s", data, pos)
        end = pos+12+size
        if end > len(data) or zlib.crc32(data[pos+4:end-4]) != struct.unpack_from(">I", data, end-4)[0]:
            raise ValueError("CRC")
        if kind == b"IDAT":
            compressed.extend(data[pos+8:end-4])
        elif kind == b"IEND" and size == 0 and compressed and end == len(data):
            break
        else:
            raise ValueError("Niekanoniczny generator PNG")
        pos = end
    else:
        raise ValueError("Niepełny PNG")
    stride = n*channels+1
    expected = n*stride
    d = zlib.decompressobj()
    pixels = d.decompress(compressed, expected+1)
    if len(pixels) != expected or not d.eof or d.unconsumed_tail or d.unused_data:
        raise ValueError("Nieprawidłowe dane PNG")
    seams = True
    for y in range(n):
        off = y*stride
        if pixels[off] != 0:
            raise ValueError("Nieobsługiwany filtr")
        if pixels[off+1:off+1+channels] != pixels[off+stride-channels:off+stride]:
            seams = False
    return seams and pixels[1:stride] == pixels[-stride+1:], pixels


def map_check(raw, n, channels):
    return _scan(raw, n, channels)[0]


def _archive(archive, preview, retain, recipe_out=None):
    if not isinstance(archive, bytes) or not 0 < len(archive) <= MAX_ARCHIVE:
        raise ValueError("Archiwum")
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        names = z.namelist()
        if len(names) != 5 or set(names) != set(NAMES + ("report.json",)):
            raise ValueError("Układ archiwum")
        for name in names:
            info = z.getinfo(name)
            limit = 65536 if name == "report.json" else MAX_MAP
            if (not 0 < info.file_size <= limit or info.flag_bits & 1
                    or info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
                raise ValueError("Rozmiar lub format mapy")
        report = json.loads(z.read("report.json"))
        recipe = report.get("recipe", {})
        n = recipe.get("resolution")
        if type(n) is not int or n not in (256, 512, 1024) or report.get("maps") != list(NAMES):
            raise ValueError("Raport")
        seams = 0
        maps = []
        for i, name in enumerate(NAMES):
            raw = z.read(name)
            if i == 0 and raw != preview:
                raise ValueError("Podgląd niezgodny")
            same, pixels = _scan(raw, n, 3 if i < 2 else 1)
            seams += same
            if retain:
                maps.append(pixels)
        if recipe_out is not None:
            recipe_out.update(recipe)
        return n, recipe.get("kind") == "metal", seams, maps


def archive_report(archive, preview):
    n, _, seams, _ = _archive(archive, preview, False)
    return result(n, len(NAMES), seams)


def result(n, good, seams):
    return (f"Materiał PBR {n} × {n}: {good}/4 map poprawnych strukturalnie, "
            f"{seams}/4 z identycznymi przeciwległymi krawędziami.\n"
            "Odczyt zapisanego wyniku; bez ponownego generowania. "
            "Nie oceniam automatycznie wyglądu ani działania materiału w silniku.")


def latest_blobs068(db):
    # First select a reference. Loading the blobs of the last 40 chat entries
    # here used to copy up to hundreds of MiB, even for an unrelated picture.
    rows = db.execute("""SELECT a.detail,COALESCE(r.source_id,m.id)
        FROM chat_messages m JOIN chat_anchors a ON a.message_id=m.id
        LEFT JOIN chat_media_refs r ON r.message_id=m.id
        WHERE m.role='assistant' AND m.id>(SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1)
        ORDER BY m.id DESC LIMIT 40""")
    for detail, mid in rows:
        try:
            a = json.loads(detail)
        except (ValueError, TypeError, RecursionError):
            continue
        if isinstance(a, dict) and a.get("kind") == "material":
            row = db.execute("""SELECT png,archive FROM chat_media
                WHERE message_id=? AND length(png) BETWEEN 1 AND ? AND length(archive) BETWEEN 1 AND ?""",
                             (mid, MAX_MAP, MAX_ARCHIVE)).fetchone()
            if row is None:
                raise ValueError("Brak kompletu map")
            return mid,row[0],row[1]
    return None


def read_latest(db, retain=False, recipe_out=None, archive_out=None):
    row=latest_blobs068(db)
    if row is None:return None
    _,preview,archive=row
    result=_archive(archive,preview,retain,recipe_out)
    if archive_out is not None:archive_out.append(archive)
    return result


def latest(db):
    try:
        record = read_latest(db)
        if record is None:
            return EMPTY
        n, _, seams, _ = record
        return result(n, len(NAMES), seams)
    except READ_ERRORS:
        return INVALID
