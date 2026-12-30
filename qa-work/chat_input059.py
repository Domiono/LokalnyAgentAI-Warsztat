"""Verify pending drafts with a real chat server and a deterministic delivery barrier.

The client receives the actual response after the second draft is typed. The
barrier never fabricates a positive response and never touches production code.
"""
from pathlib import Path
import tempfile
from playwright.sync_api import sync_playwright,expect
from desktop_resume059 import session, OUT

BARRIER="""() => {
    const actual=window.fetch.bind(window);
    window.testGate={calls:0,parked:false,mode:'real'};
    window.fetch=async (path,options)=>{
        const gate=window.testGate;
        if(path!=='/api/chat_stream')return actual(path,options);
        gate.calls++;
        if(gate.mode==='offline')throw new Error('test disconnected');
        if(gate.mode==='held-offline'){
            await new Promise(resolve=>{gate.parked=true;gate.resume=resolve});
            gate.parked=false;
            throw new Error('test disconnected');
        }
        const response=await actual(path,options);
        if(gate.mode==='held'){
            await new Promise(resolve=>{gate.parked=true;gate.resume=resolve});
            gate.parked=false;
        }
        return response;
    };
}"""


def run(page):
    page.set_viewport_size({"width":360,"height":680})
    errors=[]
    page.on("pageerror",lambda _:errors.append("script failed"))
    page.evaluate(BARRIER)
    def mode(value):
        page.evaluate("value=>window.testGate.mode=value",value)
    def calls():
        return page.evaluate("()=>window.testGate.calls")
    def parked():
        page.wait_for_function("()=>window.testGate.parked")
    field=page.locator("#chat-input")
    button=page.locator("#chat-send")
    replies=page.locator("#chat-history .bubble.assistant")
    mode("held")
    first="Przelicz 180 l/h na l/min"
    second="Przelicz 300 l/h na l/min"
    field.fill(first)
    button.click()
    parked()
    expect(button).to_be_disabled()
    field.fill(second)
    page.evaluate("()=>window.testGate.resume()")
    expect(button).to_be_enabled()
    expect(replies.last).to_contain_text("180 l/h = 3 l/min.")
    assert field.input_value()==second, "pending draft lost when previous response arrived"
    assert calls()==1
    print("PASS pending draft survives a real reply",flush=True)
    mode("real")
    field.press("Control+Enter")
    expect(replies.last).to_contain_text("300 l/h = 5 l/min.")
    expect(field).to_have_value("")
    expect(button).to_be_enabled()
    assert calls()==2
    field.fill("Linia pierwsza")
    field.press("End")
    field.press("Enter")
    field.press_sequentially("Druga")
    expect(field).to_have_value("Linia pierwsza\nDruga")
    field.evaluate("""el=>el.dispatchEvent(new KeyboardEvent('keydown',
      {key:'Enter',ctrlKey:true,isComposing:true,bubbles:true,cancelable:true}))""")
    assert calls()==2
    field.fill("a"*8001)
    field.press("Control+Enter")
    expect(page.locator("#chat-size")).to_contain_text("8001")
    assert calls()==2 and len(field.input_value())==8001
    field.fill("🐟"*4100)
    expect(page.locator("#chat-size")).to_be_hidden()
    print("PASS multiline, composing event and Unicode budget",flush=True)
    mode("offline")
    field.fill(first)
    button.click()
    expect(button).to_be_enabled()
    expect(field).to_have_value(first)
    assert calls()==3
    mode("held-offline")
    button.click()
    parked()
    field.fill(second)
    field.press("Control+Enter")
    assert calls()==4
    page.evaluate("()=>window.testGate.resume()")
    expect(button).to_be_enabled()
    expect(field).to_have_value(second)
    mode("held")
    button.click()
    parked()
    expect(field).to_have_value("")
    field.fill(second)
    page.evaluate("()=>window.testGate.resume()")
    expect(button).to_be_enabled()
    expect(field).to_have_value(second)
    assert calls()==5
    mode("real")
    field.fill("A 420?")
    field.press("Control+Enter")
    expect(replies.last).to_contain_text("420 l/h = 7 l/min.")
    expect(button).to_be_enabled()
    expect(field).to_have_value("")
    expect(field).to_be_in_viewport()
    assert not errors and calls()==6
    expect(replies).to_have_count(4)
    print("PASS disconnect recovery, identical draft, no double submit and follow-up",flush=True)
    for w,h in ((320,480),(720,320),(360,640),(1280,720)):
        page.set_viewport_size({"width":w,"height":h})
        field.fill(second)
        expect(field).to_be_in_viewport()
        expect(button).to_be_in_viewport()
        expect(field).to_have_value(second)
        sizes=page.evaluate("""() => {
            const stream=document.getElementById('chat-stream');
            const editor=document.getElementById('chat-input');
            const action=document.getElementById('chat-send');
            return [stream.clientHeight,stream.clientWidth,stream.scrollWidth,
                    editor.clientWidth,action.getBoundingClientRect().right,
                    editor.getBoundingClientRect().bottom];
        }""")
        assert sizes[0]>=105 and sizes[1]+1>=sizes[2] and sizes[3]>=90 and sizes[4]<=w and sizes[5]<=h, sizes
        page.screenshot(path=str(OUT/("composer-%d-%d.png"%(w,h))))
    print("PASS compact desktop sizes and draft",flush=True)
    toggle=page.locator("#chat-starters summary")
    copy=page.get_by_role("button",name="Edytuj kopię ostatniej wiadomości")
    toggle.click()
    expect(copy).to_be_visible()
    copy.click()
    expect(field).to_have_value(second)
    expect(replies).to_have_count(4)
    field.fill("   ")
    copy.click()
    expect(field).to_have_value("   ")
    field.fill("")
    copy.click()
    expect(field).to_be_focused()
    expect(field).to_have_value("A 420?")
    expect(replies).to_have_count(4)
    assert calls()==6
    field.fill("A 480?")
    field.press("Control+Enter")
    expect(replies.last).to_contain_text("480 l/h = 8 l/min.")
    expect(button).to_be_enabled()
    expect(replies).to_have_count(5)
    expect(page.locator("#chat-history .bubble.user").nth(3)).to_have_text("A 420?")
    assert calls()==7 and not errors
    field.fill("Nowy temat")
    button.click()
    expect(button).to_be_enabled()
    expect(replies).to_have_count(6)
    toggle.click()
    expect(page.locator("#chat-starter-options button").first).to_be_visible()
    expect(copy).to_have_count(0)
    assert calls()==8 and not errors
    print("PASS copy to editor only, draft and original unchanged, reset excluded",flush=True)

    # A missing/obsolete local invite gives guidance, without cache or automatic retries.
    for fragment in ("","#stale-synthetic-qa"):
        locked=page.context.new_page()
        unauthorized=[]
        requests=[]
        locked.on("response",lambda r:unauthorized.append(r.status) if r.status==403 else None)
        locked.on("request",lambda r:requests.append(r.method) if "/api/" in r.url else None)
        try:
            locked.set_viewport_size({"width":320,"height":480})
            locked.goto(page.url+fragment)
            expect(locked.locator("#session-help")).to_be_visible()
            expect(locked.locator("#session-help")).to_contain_text("pełny adres")
            expect(locked.locator("#chat-input")).to_be_hidden()
            expect(locked.locator("#tools-toggle")).to_be_hidden()
            assert locked.evaluate("()=>[location.hash,localStorage.length,sessionStorage.length]")==["",0,0]
            if fragment:
                assert unauthorized
            else:
                assert not requests
            assert not page.context.cookies()
            assert "A 420?" not in locked.locator("body").inner_text()
            locked.screenshot(path=str(OUT/"session-guidance.png"))
        finally:
            locked.close()
    expect(page.locator("#session-help")).to_be_hidden()
    expect(page.locator("#chat-input")).to_be_visible()
    expect(replies).to_have_count(6)
    assert calls()==8 and not errors
    print("PASS session guidance on missing and stale invite, no saved token or cross-tab history",flush=True)




if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        try:
            root=Path(td)
            with session(browser,root,root,"input") as page:
                run(page)
        finally:
            browser.close()
