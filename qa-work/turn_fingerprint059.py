"""Pair the two clients' stored responses from disposable, numbered QA examples."""
import hashlib
import json
from contextlib import closing
import sqlite3


def fingerprint(text):
    if not isinstance(text,str) or not text.strip():
        raise AssertionError("Synthetic exchange has no saved message")
    return hashlib.sha256(text.replace("\r\n","\n").encode("utf-8")).hexdigest()


def desktop_pair(folder,omitted=False):
    db_path=folder/"memory.sqlite"
    assert db_path.is_file()
    with closing(sqlite3.connect(db_path.as_uri()+"?mode=ro",uri=True)) as db:
        pair=db.execute("SELECT role,content FROM chat_messages ORDER BY id DESC LIMIT 2").fetchall()
    assert pair and pair[0][0]=="assistant"
    if omitted:
        assert len(pair)==1 or pair[1][0]=="assistant"
        return "",pair[0][1]
    assert len(pair)==2 and pair[1][0]=="user"
    return pair[1][1],pair[0][1]


def record(system,suite,index,row,pair):
    request,response=pair
    if row.get("exact"):
        assert row["expect"]==response, (suite,index,"non-exact persisted answer")
    else:
        assert row["expect"] in response, (suite,index,"expected text missing in last persisted answer")
    # Retain hashes, never raw messages, credentials, test project paths or personal data.
    stamp=dict(client=system,suite=suite,index=index,
               input=fingerprint(row["input"]),saved_input=fingerprint(request) if request else None,
               reply=fingerprint(response),chars=len(response),lines=len(response.splitlines()))
    print("PAIR059 "+json.dumps(stamp,ensure_ascii=True,separators=(",",":")),flush=True)
