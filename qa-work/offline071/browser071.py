"""Actual local Chromium UI; nonlocal DNS/transport cut before any network."""
import pathlib,tempfile,threading,queue,json,socket,unittest,os
from http.server import HTTPServer
from unittest.mock import patch
from playwright.sync_api import sync_playwright,expect
import gui,agent
from fixtures070 import files
class Browser(unittest.TestCase):
 def test_visible_scope_local_then_explicit_online_and_failed_send(self):
  with tempfile.TemporaryDirectory() as td:
   p=pathlib.Path(td);root=p/'project';root.mkdir();original=files()
   for k,v in original.items():(root/k).write_bytes(v)
   ready=queue.Queue();dns_calls=[];outbound=[]
   orig_dns=socket.getaddrinfo;orig_conn=socket.create_connection
   def dns(host,*a,**k):
    if host=='127.0.0.1':return orig_dns(host,*a,**k)
    dns_calls.append(host);return [(socket.AF_INET,socket.SOCK_STREAM,6,'',('93.184.216.34',443))]
   def connect(address,*a,**k):
    if address[0]=='127.0.0.1':return orig_conn(address,*a,**k)
    outbound.append(address);raise OSError('synthetic outbound cut')
   def worker():
    state=gui.State(agent.Workspace(root),agent.Memory(p/'h.sqlite'),gui.PhotoOnlyModel(),network=False)
    with HTTPServer(('127.0.0.1',0),gui.Handler) as s:
     s.state=state;ready.put((s,s.server_port,state.token))
     try:s.serve_forever()
     finally:state.m.db.close()
   t=threading.Thread(target=worker,daemon=True);t.start();server,port,token=ready.get(timeout=5)
   try:
    with patch.object(socket,'getaddrinfo',dns),patch.object(socket,'create_connection',connect),sync_playwright() as pw:
     options={'executable_path':os.getenv('BOB_PILOT070_CHROMIUM')} if os.getenv('BOB_PILOT070_CHROMIUM') else {}
     b=pw.chromium.launch(**options,headless=True,args=['--disable-background-networking','--disable-component-update','--disable-sync','--no-sandbox'])
     page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
     def deny_external(route):
      if route.request.url.startswith('http://127.0.0.1:'+str(port)+'/'):route.continue_()
      else:route.abort()
     page.route('**/*',deny_external)
     page.goto('http://127.0.0.1:'+str(port)+'/#'+token)
     mode=page.locator('#turn-ceiling071');draft=page.locator('#chat-input');send=page.locator('#chat-send');bubbles=page.locator('#chat-history .bubble');expect(mode).to_be_visible()
     def turn(text,choice,count,expected):
      mode.select_option(choice);draft.fill(text);send.click();expect(bubbles).to_have_count(count);expect(bubbles.last).to_contain_text(expected);expect(send).to_be_enabled()
     turn('Czym jest porcelana?','local_only',2,'Nie mam teraz dostępnego modelu tekstowego')
     expect(page.locator('#turn-ceiling-status071')).to_have_text('Ta wiadomość: lokalnie.');expect(mode).to_have_value('legacy')
     self.assertEqual((dns_calls,outbound),([],[]))
     turn('Sprawdź strukturę CSV w pliku Tabela.csv','local_only',4,'CSV:')
     self.assertEqual((dns_calls,outbound),([],[]))
     turn('Otwórz https://www.iana.org/about','local_only',6,'Tryb lokalny')
     self.assertEqual((dns_calls,outbound),([],[]))
     # Simulate delivery failure, retain exact draft and chosen restriction.
     page.route('**/api/chat_stream',lambda route:route.abort())
     text='Czym jest pompa ciepła?';mode.select_option('local_only');draft.fill(text);send.click();expect(send).to_be_enabled();expect(draft).to_have_value(text);expect(mode).to_have_value('local_only');expect(bubbles).to_have_count(6)
     page.unroute('**/api/chat_stream')
     turn(text,'local_only',8,'Nie mam teraz dostępnego modelu tekstowego')
     self.assertEqual((dns_calls,outbound),([],[]))
     turn('Wyszukaj w Wikipedii dyfuzja','legacy',10,'Nie udało się wyszukać')
     self.assertTrue(dns_calls and outbound);self.assertEqual(errors,[]);b.close()
   finally:server.shutdown();t.join(timeout=5)
   self.assertEqual(original,{f.name:f.read_bytes() for f in root.iterdir()})
if __name__=='__main__':unittest.main(verbosity=2)
