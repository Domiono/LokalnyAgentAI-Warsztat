"""Decode a bounded public page without guessing local code pages from bytes."""
from html.parser import HTMLParser
import re


class Invalid(ValueError):
    def __init__(self):
        # Never copy server-provided charset strings or raw bytes into the chat.
        super().__init__("Nie potwierdziłem kodowania tekstu strony.")


_NAMES = {
    "utf-8": "utf-8", "utf8": "utf-8",
    "us-ascii": "ascii", "ascii": "ascii",
    "windows-1250": "cp1250", "cp1250": "cp1250",
    "windows-1252": "cp1252", "cp1252": "cp1252",
    "iso-8859-2": "iso8859-2", "iso8859-2": "iso8859-2", "latin2": "iso8859-2",
    "iso-8859-1": "iso8859-1", "iso8859-1": "iso8859-1", "latin1": "iso8859-1",
}
_CONTROLS = re.compile(r"[\x00-\x08\x0b\x0e-\x1f\x7f-\x9f]")


def _name(raw):
    label = (raw or "").strip().lower()
    if label not in _NAMES:
        raise Invalid()
    return _NAMES[label]


def _declared(content_type):
    # Duplicate Content-Type headers from http.client are comma-joined.
    if len(content_type) > 16384 or "," in content_type:
        raise Invalid()
    encoding = None
    for field in content_type.split(";")[1:]:
        key, _, value = field.partition("=")
        if key.strip().lower() != "charset":
            continue
        if encoding is not None:
            raise Invalid()
        label = value.strip()
        if len(label) >= 2 and label[0] in ('"', "'") and label[-1] == label[0]:
            label = label[1:-1]
        encoding = _name(label)
    return encoding


class _Head(HTMLParser):
    """Only direct declarations at the start of HTML. Ignore script and comment text."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.names = set()
        self.done = False
        self.literal = None

    def handle_starttag(self, tag, attrs):
        if self.done or self.literal:
            return
        if tag in ("title", "script", "style"):
            self.literal = tag
        elif tag == "meta":
            # HTML keeps the first occurrence of an attribute.
            values = dict(reversed(attrs))
            if "charset" in values:
                self.names.add(_name(values["charset"]))
            if (values.get("http-equiv") or "").strip().lower() == "content-type":
                name = _declared(values.get("content") or "")
                if name:
                    self.names.add(name)
        elif tag not in ("html", "head", "link", "base"):
            self.done = True

    def handle_data(self, text):
        if self.literal is None and text.strip():
            self.done = True

    def handle_endtag(self, tag):
        if self.literal:
            if tag == self.literal:
                self.literal = None
        elif tag in ("head", "html", "body"):
            self.done = True


def _html_charset(data, start):
    prefix = data[start:1024].decode("latin1")
    if "charset" not in prefix.lower():
        return None
    head = _Head()
    try:
        head.feed(prefix)  # Deliberately do not complete a truncated start tag.
    except AssertionError:  # HTMLParser rejects unknown marked sections.
        raise Invalid() from None
    if len(head.names) > 1:
        raise Invalid()
    return next(iter(head.names), None)


def decode(data, content_type):
    """Refuse ambiguous declarations before recording any excerpt or link."""
    encoding = _declared(content_type)
    bom = data.startswith(b"\xef\xbb\xbf")
    if content_type.partition(";")[0].strip().lower() == "text/html":
        meta = _html_charset(data, 3 if bom else 0)
        if encoding and meta and encoding != meta:
            raise Invalid()
        encoding = encoding or meta
    if bom:
        if encoding not in (None, "utf-8"):
            raise Invalid()
        encoding = "utf-8-sig"
    try:
        text = data.decode(encoding or "utf-8", errors="strict")
    except UnicodeError:
        raise Invalid() from None
    if _CONTROLS.search(text):
        raise Invalid()
    return text
