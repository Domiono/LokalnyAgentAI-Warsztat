"""Optional archive-only reference for inline HTML text. No app dependency."""
import hashlib
import json


TAGS = {"a", "b", "code", "span", "em", "strong", "kbd", "abbr", "i", "u",
        "tt", "samp", "sub", "sup", "small", "mark"}
PER_PAGE = 36


def examples(folder, docs):
    # Independent DOM, without layout or scripts. Use small standalone
    # paragraphs that have visible inline formatting and no block children.
    from lxml import html

    result = []
    for name in sorted(docs):
        parser = html.HTMLParser(encoding="UTF-8", no_network=True)
        page = html.fromstring((folder / name).read_bytes(), parser=parser)
        candidates = []
        for element in page.xpath("//p"):
            if not len(element):
                continue
            children = list(element.iterdescendants())
            if any(child.tag not in TAGS for child in children):
                continue
            if any(key in child.attrib for child in [element, *children]
                   for key in ("hidden", "style", "aria-hidden")):
                continue
            text = " ".join("".join(element.itertext()).split())
            if not 30 <= len(text) <= 300 or not text.isprintable() or len(text.split()) < 5:
                continue
            raw = html.tostring(element, encoding="unicode", with_tail=False)
            if len(raw) > 6000 or "\n\n" in raw:
                continue
            candidates.append({"file": name, "html": raw, "expected": text})
        if not candidates:
            raise AssertionError("No inline cases in " + name)
        if len(candidates) > PER_PAGE:
            candidates = [candidates[i * len(candidates) // PER_PAGE] for i in range(PER_PAGE)]
        result.extend(candidates)
    if not any(row["changed"] for row in docs.values()) and len(result) != 385:
        raise AssertionError("Unexpected inline sample count. Check input files and lxml version.")
    return result


def compare(folder, docs, out, rounds):
    import public_web

    records = examples(folder, docs)
    for _ in range(rounds):
        failures = 0
        for row in records:
            text = public_web.extract(row["html"].encode(), docs[row["file"]]["url"])
            if row["expected"] not in text["evidence"]:
                failures += 1
        print("Python inline exact", len(records) - failures, "of", len(records), flush=True)
        if failures:
            raise AssertionError("Paragraphs differ from reference")
    # Keep raw samples in the temporary working directory only. Share the
    # verified array with the Java reader so both clients see identical input.
    raw = json.dumps(records, ensure_ascii=False).encode()
    path = out / "inline.json"
    path.write_bytes(raw)
    print("Inline sample SHA-256", hashlib.sha256(raw).hexdigest(), flush=True)
    return path
