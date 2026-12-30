"""Use one real SQLite profile, independent projects and six separate desktop processes."""
from pathlib import Path
import tempfile
from playwright.sync_api import sync_playwright
from desktop_resume059 import OUT,session,send
from scenarios import cases,fixtures,FILE_PAIRS


def run(browser,root):
    a=root/"garden"
    b=root/"office"
    for folder in (a,b):
        folder.mkdir()
        fixtures(folder,"regresja")
    turns=cases("regresja")
    def message(page,i):
        row=turns[i]
        send(page,row["input"],row["expect"])
    def apply(page,save):
        button="Zapisz poprawkę" if save else "Cofnij poprawkę"
        before,after=FILE_PAIRS["math.py"]
        target=a/"math.py"
        assert target.read_bytes()==(before if save else after)
        page.locator("#chat-local").get_by_text(button,exact=True).click()
        text="Zapisano math.py" if save else "Cofnięto poprawkę w math.py"
        page.locator("#chat-history .bubble.assistant").last.get_by_text(text,exact=False).first.wait_for(timeout=15000)
        assert target.read_bytes()==(after if save else before)
    with session(browser,root,a,"example-0") as page:
        message(page,0)
    with session(browser,root,b,"example-1") as page:
        message(page,11)
    with session(browser,root,a,"example-2") as page:
        for i in range(1,6):
            message(page,i)
        apply(page,True)
        message(page,6)
    with session(browser,root,a,"example-3") as page:
        message(page,7)
        message(page,8)
        apply(page,False)
        message(page,9)
    with session(browser,root,a,"example-4") as page:
        message(page,10)
    with session(browser,root,a,"example-5") as page:
        message(page,11)
    assert (a/"math.py").read_bytes()==(b/"math.py").read_bytes()==FILE_PAIRS["math.py"][0]
    print("PASS actual restart, project boundary, save, rollback, regression notice, removal")


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as td, sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        try:
            run(browser,Path(td))
        finally:
            browser.close()
