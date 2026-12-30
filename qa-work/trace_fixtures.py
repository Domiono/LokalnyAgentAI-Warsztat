"""A fictional project for public CI. The marker must never be shown in the answer."""
from pathlib import Path

MARK="LOCAL_MARKER_059"
SOURCE=b"def get(row):\r\n    return row['LOCAL_MARKER_059']\r\n"
LOG=(b'Traceback (most recent call last):\n  File "C:\\demo\\entry.py", line 7, in <module>\n'
     b'    get({})\n  File "C:\\demo\\store.py", line 2, in get\n'
     b"    return row['LOCAL_MARKER_059']\n           ~~~^^^^^^^^^^^^^^^^^^^^\nKeyError: 'LOCAL_MARKER_059'\n")
FILES={"store.py":SOURCE,"lookup.txt":LOG,"wrong.txt":LOG.replace(b"line 2",b"line 4"),"broken.txt":LOG+LOG}


def create(folder):
    for name,value in FILES.items():
        (Path(folder)/name).write_bytes(value)
