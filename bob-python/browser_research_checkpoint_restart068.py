"""Actual Windows Chromium, terminate completed saved UI and reopen same SQLite."""
from playwright.sync_api import sync_playwright,expect
import tempfile,time
from pathlib import Path
from research_checkpoint_restart_fixture068 import *
with tempfile.TemporaryDirectory() as td:
 d=Path(td);p=None
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True)
   def open_page(addr):
    page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(addr);expect.set_options(timeout=30000);return page
   def send(page,q):page.locator("#chat-input").fill(q);page.locator("#chat-send").click()
   def last(page,t):expect(page.locator("#chat-history .bubble").last).to_contain_text(t);expect(page.locator("#chat-send")).to_be_enabled()
   def close(page):
    page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");page.close()
   p,addr=start(d);page=open_page(addr)
   send(page,Q);deadline=time.monotonic()+12
   while not (d/"second").exists() and time.monotonic()<deadline:time.sleep(.03)
   assert (d/"second").exists()
   page.locator("#research-stop").click();last(page,STOPPED)
   rows,a=checkpoint(d);page.screenshot(path="checkpoint-restart068-before.png")
   close(page);finish(p);p=None
   # New OS process, new browser page, same persistent data.
   p,addr=start(d,True);page=open_page(addr)
   last(page,STOPPED);assert history(d)==rows
   page.screenshot(path="checkpoint-restart068-loaded.png")
   send(page,RESUME);last(page,RESUMED);expect(page.locator("#chat-history .bubble").last).to_contain_text(BODY[0]);expect(page.locator("#chat-history .bubble").last).not_to_contain_text(BODY[1])
   new_rows,b=checkpoint(d);assert new_rows[:len(rows)]==rows and b==a
   page.screenshot(path="checkpoint-restart068-offline.png")
   close(page);finish(p);p=None;browser.close()
  print("PASS Windows actual process close/reopen after completed checkpoint save: exact original history/anchor restored and no new GET")
 finally:
  if p is not None and p.poll() is None:p.terminate();p.wait(timeout=10)
