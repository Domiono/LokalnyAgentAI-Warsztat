"""Check the real desktop process and DOM for 100 turns and five complete restarts."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
import time
from playwright.sync_api import sync_playwright, expect
from desktop_resume059 import session, OUT, send
from mixed059 import turns, prepare, fingerprint, report, restart_after, check_history, COUNT


def history(root, log):
    with closing(sqlite3.connect(root/"memory.sqlite")) as db:
        db.row_factory=sqlite3.Row
        rows=db.execute("select role,content from chat_messages order by id").fetchall()
        check_history(log,rows)
        assert not db.execute("select 1 from chat_anchors where message_id not in (select id from chat_messages)").fetchone()
        assert not db.execute("select 1 from chat_media_refs where message_id not in (select id from chat_messages)").fetchone()
        assert not db.execute("select 1 from chat_media where message_id not in (select id from chat_messages) "
                              "and message_id not in (select source_id from chat_media_refs)").fetchone()
        assert db.execute("pragma quick_check").fetchone()[0]=="ok"
        return db.execute("select coalesce(sum(length(png)),0) from chat_media").fetchone()[0]


def verify(page, cdp, index, root, log):
    size=history(root,log)
    expect(page.locator("#chat-history .bubble.assistant").last).to_contain_text(log[-1]["expect"])
    expect(page.locator("#chat-input")).to_be_in_viewport()
    expect(page.locator("#chat-send")).to_be_in_viewport()
    expect(page.locator("#chat-send")).to_be_enabled()
    counts=page.evaluate("""() => {
        let doc=document.documentElement;
        let s=document.getElementById('chat-stream');
        let i=document.getElementById('chat-input');
        let b=document.getElementById('chat-send');
        return [doc.clientWidth,doc.scrollWidth,s.clientWidth,s.scrollWidth,
                i.clientWidth,b.getBoundingClientRect().right,
                document.querySelectorAll('#chat-history .bubble').length,
                document.querySelectorAll('#chat-history img').length];
    }""")
    assert counts[1]<=counts[0]+1 and counts[3]<=counts[2]+2,("horizontal overflow",counts)
    assert counts[4]>=90 and counts[5]<=counts[0]+1,("clipped composer",counts)
    assert counts[6]<=40 and counts[7]<=4,counts
    cdp.send("HeapProfiler.collectGarbage")
    heap=cdp.send("Runtime.getHeapUsage")["usedSize"]
    return dict(turn=index,width=counts[0],chat_rows=counts[6],images=counts[7],v8_live=heap,png_bytes=size)


def roundtrip(browser, root):
    OUT.mkdir(exist_ok=True)
    folder=root/"demo"
    folder.mkdir()
    prepare(folder)
    original=fingerprint(folder)
    plan=list(turns())
    samples=[]
    times=[]
    errors=[]
    assert len(plan)==COUNT
    i=0
    restarts=0
    try:
        while i<len(plan):
            with session(browser,root,folder,"mixed-"+str(restarts)) as page:
                page.on("pageerror", lambda _: errors.append("JS error"))
                cdp=page.context.new_cdp_session(page)
                if i:
                    samples.append(verify(page,cdp,i,root,plan[:i]))
                try:
                    while i<len(plan):
                        width,height=[(360,720),(704,412),(1280,800),(412,840)][(i//5)%4]
                        page.set_viewport_size({"width":width,"height":height})
                        step=plan[i]
                        start=time.monotonic()
                        send(page,step["input"],step["expect"])
                        times.append(time.monotonic()-start)
                        i+=1
                        assert not errors
                        if i%5==0 or restart_after(i-1):
                            samples.append(verify(page,cdp,i,root,plan[:i]))
                            assert fingerprint(folder)==original
                            report("desktop",times,samples)
                        if restart_after(i-1):
                            restarts+=1
                            break
                except BaseException:
                    page.screenshot(path=str(OUT/"mixed-failed.png"))
                    raise
        assert restarts==5 and len(times)==COUNT and not errors
        history(root,plan)
        assert fingerprint(folder)==original
        print("PASS actual desktop mixed session, 100 turns, five restarts, retained history and unchanged files")
    finally:
        report("desktop",times,samples)


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as root, sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        try:
            roundtrip(browser,Path(root))
        finally:
            browser.close()
