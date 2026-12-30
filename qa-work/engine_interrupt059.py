"""Interrupt real writing from the local desktop webview, then reuse the same chat."""
from concurrent.futures import ThreadPoolExecutor
from http.server import HTTPServer
import os
from pathlib import Path
import time
from unittest.mock import patch

from gui import Handler
from model_stop059 import MESSAGE

PROMPT = "Napisz długą opowieść o podróży żółwia po lesie. Około dwustu słów."
NEXT = "Przelicz 660 l/h na l/min"


def exercise(server, process, port):
    from playwright.sync_api import sync_playwright, expect
    try:
        with sync_playwright() as pw:
            opts={}
            if os.environ.get("BOB_QA_BROWSER"):
                opts["executable_path"]=os.environ["BOB_QA_BROWSER"]
            browser=pw.chromium.launch(**opts)
            try:
                page=browser.new_page(viewport={"width":720,"height":420})
                try:
                    page.goto(f"http://127.0.0.1:{port}/#{server.state.token}")
                except Exception:
                    raise RuntimeError("The test window did not open") from None
                field=page.locator("#chat-input")
                send=page.locator("#chat-send")
                stop=page.locator("#model-stop")
                last=page.locator("#chat-history .bubble.assistant").last
                expect(stop).to_be_hidden()
                field.fill(PROMPT)
                send.click()
                expect(stop).to_be_visible(timeout=30000)
                expect(stop).to_be_in_viewport()
                expect(page.locator("#research-stop")).to_be_hidden()
                expect(send).to_be_disabled()
                field.fill(NEXT)
                # The engine log must confirm receipt, not just a queued UI command.
                log = Path(server.state.agent.model.logdir) / "local-agent-engine.log"
                deadline=time.monotonic()+15
                while "processing task" not in log.read_text(encoding="utf-8",errors="replace") and time.monotonic()<deadline:
                    time.sleep(.04)
                assert "processing task" in log.read_text(encoding="utf-8",errors="replace")
                assert process.poll() is None
                start=time.monotonic()
                stop.click()
                expect(send).to_be_enabled(timeout=16000)
                expect(stop).to_be_hidden()
                expect(last).to_have_text(MESSAGE)
                elapsed=time.monotonic()-start
                assert process.poll() is not None
                expect(field).to_have_value(NEXT)
                field.press("Control+Enter")
                expect(last).to_have_text("660 l/h = 11 l/min.")
                expect(stop).to_be_hidden()
                # A bare reload lacks the ephemeral fragment by design. Reopen
                # through the original in-memory launcher address instead.
                try:
                    page.goto("about:blank")
                    page.goto(f"http://127.0.0.1:{port}/#{server.state.token}")
                except Exception:
                    raise RuntimeError("The test window did not reopen") from None
                expect(last).to_have_text("660 l/h = 11 l/min.")
                return elapsed
            finally:
                browser.close()
    finally:
        server.shutdown()


def check_interrupt(state, manager):
    manager.ensure()
    process=manager.proc
    assert process is not None and process.poll() is None
    with HTTPServer(("127.0.0.1",0), Handler) as server, patch("gui.public_status",return_value=True):
        server.state=state
        with ThreadPoolExecutor(max_workers=1) as pool:
            result=pool.submit(exercise,server,process,server.server_port)
            server.serve_forever(poll_interval=.1)
            elapsed=result.result()
    assert manager.proc is None and not manager.is_ready()
    assert "LOCAL_AGENT_API_KEY" not in os.environ
    assert [r["content"] for r in state.chat.history()[-4:]]==[PROMPT,MESSAGE,NEXT,"660 l/h = 11 l/min."]
    assert PROMPT not in [r["content"] for r in state.chat.history(context_only=True)]
    assert not state.proposals()
    reply=state.chat.send("Napisz opis rzeki w pięciu słowach.")["answer"]
    assert reply.strip() and manager.is_ready() and manager.proc is not process
    print("PASS real text stop, no partial output, preserved draft, history, offline tools and new process",
          {"stop_with_ui_s":round(elapsed,3),"restarted_words":len(reply.split())}, flush=True)
    return dict(stop_with_ui_s=round(elapsed,3),restarted_words=len(reply.split()))
