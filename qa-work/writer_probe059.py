"""Instrument only the disposable Android test build.

The probe emits a fixed vocabulary and bounded integers. It never writes
prompts, generated words, exception messages, model paths or request bodies.
Existing conditions, requests, sampling and model calls are unchanged.
"""
from pathlib import Path
import re
import sys


REJECTIONS = frozenset(("comment", "comma", "tail", "shape", "fragment", "repeat", "letter", "unfinished"))


def rejection_probe(source):
    """Derive a diagnostic twin. Do not edit the production acceptance path."""
    header = "    static boolean usable(String text, String constrainedQuery) {"
    if source.count(header) != 1:
        raise ValueError("Unexpected writer checks")
    start = source.index(header)
    stop = source.index("\n    }", start) + len("\n    }")
    helper = source[start:stop]
    rules = {
        header: "    static String rejection059(String text, String constrainedQuery) {",
        "if (NOTE.matcher(clean).find()) return false;":
            'if (NOTE.matcher(clean).find()) return "comment";',
        "if (constrainedQuery == null) return true;":
            'if (constrainedQuery == null) return "";',
        '|| !clean.substring(clean.lastIndexOf(\',\') + 1).trim().contains(" ")) return false;':
            '''|| !clean.substring(clean.lastIndexOf(',') + 1).trim().contains(" "))
                return clean.indexOf(',') != clean.lastIndexOf(',') ? "comma" : "tail";''',
        "if (!SHAPE.matcher(text).matches()) return false;":
            'if (!SHAPE.matcher(text).matches()) return "shape";',
        "if (MALFORMED.matcher(text).find()) return false;":
            'if (MALFORMED.matcher(text).find()) return "fragment";',
        'if (word.equals(previous) || (word.length() == 1 && !"aiouwz".contains(word))) return false;':
            '''if (word.equals(previous)) return "repeat";
            if (word.length() == 1 && !"aiouwz".contains(word)) return "letter";''',
        "if (word.length() > 3 && !longer.add(word)) return false;":
            'if (word.length() > 3 && !longer.add(word)) return "repeat";',
        "return !previous.isEmpty() && !UNFINISHED.matcher(previous).matches();":
            'return !previous.isEmpty() && !UNFINISHED.matcher(previous).matches() ? "" : "unfinished";',
    }
    for before, after in rules.items():
        if helper.count(before) != 1:
            raise ValueError("Unexpected quality rule")
        helper = helper.replace(before, after)
    if "return false;" in helper or "return true;" in helper:
        raise ValueError("Unhandled quality rule")
    return source[:stop] + "\n\n" + helper + source[stop:]


def instrument(source):
    if "BobWriterQA" in source:
        raise ValueError("The test probe is already present")
    source = rejection_probe(source)
    lines = (
        ("String draft = generate(model, payload);", '''
        android.util.Log.i("BobWriterQA", "begin");''', False),
        ("boolean good = usable(draft, null) && !enumerated;", '''
        android.util.Log.i("BobWriterQA", "draft " + limit.words + " " + actual + " "
                + (sentence ? 1 : 0) + " " + (wordList(draft) ? 1 : 0) + " " + (good ? 1 : 0));''', True),
        ("String revised = generate(model, retry);", '''
                android.util.Log.i("BobWriterQA", "retry " + (rule == null ? 0 : 1)
                        + " " + retry.optInt("max_tokens"));''', False),
        ("String revised = generate(model, retry);", '''
                if (revised != null && revised.length() <= MAX_DISPLAY) {
                    android.util.Log.i("BobWriterQA", "result " + count(revised) + " "
                            + (wordList(revised) ? 1 : 0) + " "
                            + (usable(revised, rule == null ? null : query) ? 1 : 0) + " "
                            + (limit.accepts(count(revised)) ? 1 : 0));
                    String rejected059 = rejection059(revised, rule == null ? null : query);
                    if (!rejected059.isEmpty()) android.util.Log.i("BobWriterQA", "rejection " + rejected059);
                } else {
                    android.util.Log.i("BobWriterQA", "error empty");
                }''', True),
        ("} catch (Exception unavailable) {", '''
                android.util.Log.i("BobWriterQA", "error " + (unavailable instanceof java.io.IOException
                        ? "io" : unavailable instanceof org.json.JSONException ? "json" : "other"));''', True),
    )
    for marker, injected, after in lines:
        if source.count(marker) != 1:
            raise ValueError("The test probe no longer matches the writer")
        if after:
            source = source.replace(marker, marker + injected)
        else:
            indent = injected.splitlines()[1].split("android.util.Log", 1)[0]
            source = source.replace(indent + marker, injected[1:] + "\n" + indent + marker)
    if source.count("BobWriterQA") != 7:
        raise ValueError("Incomplete test probe")
    return source


def summary(log, cycle):
    """Report only the current run. If logcat rolled over, never reuse stale data."""
    seen = 0
    data = {"state": "unavailable"}
    markers = {
        "draft": (r"([0-9]{1,3}) ([0-9]{1,4}) ([01]) ([01]) ([01])",
                  ("requested_words", "draft_words", "sentence", "draft_list", "draft_usable")),
        "retry": (r"([01]) ([0-9]{1,3})", ("grammar", "retry_token_limit")),
        "result": (r"([0-9]{1,4}) ([01]) ([01]) ([01])",
                   ("retry_words", "retry_list", "retry_usable", "retry_length_ok")),
    }
    for line in log.splitlines():
        text = line.strip()
        if text == "begin":
            seen += 1
            data = {"state": "started"}
            continue
        if not seen:
            continue
        key, _, fields = text.partition(" ")
        if key == "error" and fields in ("io", "json", "empty", "other"):
            data["state"], data["error"] = "error", fields
        if (key == "rejection" and fields in REJECTIONS and data["state"] == "result"
                and data.get("retry_usable") == 0):
            data["rejection"] = fields
        if key in markers:
            pattern, labels = markers[key]
            match = re.fullmatch(pattern, fields)
            if match:
                data["state"] = key
                data.update(zip(labels, map(int, match.groups())))
    return data if seen == cycle else {"state": "unavailable"}


def read(adb, cycle):
    try:
        log = adb("logcat", "-d", "-v", "raw", "-s", "BobWriterQA:I")
        return summary(log.decode("utf-8", "replace"), cycle)
    except Exception:
        # Diagnostics must not change the outcome of an existing lifecycle test.
        return {"state": "unavailable"}


def test():
    trace = "begin\ndraft 5 5 0 1 1\nbegin\ndraft 5 2 1 0 1\nretry 1 64\nresult 5 1 0 1\n"
    assert summary(trace, 2) == {
        "state": "result", "requested_words": 5, "draft_words": 2, "sentence": 1,
        "draft_list": 0, "draft_usable": 1, "grammar": 1, "retry_token_limit": 64,
        "retry_words": 5, "retry_list": 1, "retry_usable": 0, "retry_length_ok": 1,
    }
    assert summary(trace, 3) == {"state": "unavailable"}
    for category in REJECTIONS:
        assert summary(trace + "rejection " + category, 2)["rejection"] == category
    assert "rejection" not in summary(trace + "rejection tail extra", 2)
    assert "rejection" not in summary(trace.replace("5 1 0 1", "5 1 1 1") + "rejection fragment", 2)
    assert summary("begin\ndraft 5 5 0 1 1", 1)["state"] == "draft"
    assert summary("begin\nerror io", 1) == {"state": "error", "error": "io"}
    corrupt = "begin\nerror not-allowed\nresult 123456789 1 0 1\nretry 1 64 extra\nDO_NOT_COPY"
    assert summary(corrupt, 1) == {"state": "started"}
    assert read(lambda *args: None, 1) == {"state": "unavailable"}


if __name__ == "__main__":
    test()
    if sys.argv[1:] == ["--instrument-qa-copy"]:
        # Called from bob-android *after* the isolated emulator setup has
        # marked its temporary checkout debuggable, never for a normal build.
        manifest = Path("AndroidManifest.xml").read_text(encoding="utf-8")
        if '<application android:debuggable="true"' not in manifest:
            raise RuntimeError("Only the disposable Android debug checkout can be instrumented")
        target = Path("src/pl/localagent/ai/WritingCheck059.java")
        instrumented = instrument(target.read_text(encoding="utf-8"))
        target.write_text(instrumented, encoding="utf-8")
    elif sys.argv[1:]:
        raise SystemExit("Unknown test command")
    print("PASS writer_probe059")
