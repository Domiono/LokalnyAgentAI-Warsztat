"""Actual owned API35 Android WebView UI, synthetic loopback only; no fabricated callback."""
import json,os,sys,time,re,shlex,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,_dump_once,tap
import fixture077 as F
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').strip()==b'emulator-5554'
pkg='pl.localagent.ai.bob';MAIN=pkg+'/pl.localagent.ai.MainActivity';VISUAL=pkg+'/pl.localagent.ai.VisualBrowserActivity'
proof=Path('result/native-runtime');proof.mkdir(parents=True,exist_ok=True)
trace=Path('result/visual-handoff077-trace.txt').resolve();serverlog=Path('result/visual-handoff077-server.log').resolve()
phase='startup';checkpoints=[]
LOCAL='WWW: lokalnie (bez nowych połączeń)';STANDARD='WWW: standardowo'
HOLD='Ta wiadomość jest lokalna. Nie wysłałem publicznego ani zdalnego zapytania.'
LAUNCH='Otwórz wizualną przeglądarkę Boba'
def observed():return [json.loads(x) for x in trace.read_text().splitlines()]
def expect_trace(n):assert observed()==F.EXPECTED[:n],(phase,'exact synthetic GET count/order',observed())
def resumed():
 data=adb('shell','dumpsys','activity','activities').decode('utf-8','replace')
 lines=[x for x in data.splitlines() if 'mResumedActivity:' in x or 'topResumedActivity=' in x]
 comp=[v for line in lines for v in re.findall(r'(?<![A-Za-z0-9_.])([A-Za-z0-9_.]+/[A-Za-z0-9_.]+)(?![A-Za-z0-9_.])',line)]
 return set(comp)
def wait_for(fn,seconds=50):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  v=fn()
  if v is not None and v is not False:return v
  time.sleep(.5)
 raise AssertionError('bounded observed condition not met: '+phase)
def foreground(component):assert resumed()=={component},(phase,'wrong foreground',resumed())
def ready_foreground(component):wait_for(lambda:resumed()=={component},40)
def snapshot(component):
 foreground(component);root=ET.fromstring(_dump_once());foreground(component);return root
def bbox(n):
 m=re.fullmatch(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]',n.get('bounds',''))
 if not m:return None
 b=tuple(map(int,m.groups()));return b if b[2]>b[0] and b[3]>b[1] else None
def visible(n):return n.get('package')==pkg and n.get('visible-to-user','true')=='true' and bbox(n) is not None
def named(n,label):return n.get('text')==label or n.get('content-desc')==label
def select(root,label,klass='android.widget.Button',enabled=True):
 hits=[n for n in root.iter('node') if visible(n) and n.get('class')==klass and named(n,label) and (enabled is None or n.get('enabled')==str(enabled).lower())]
 assert len(hits)<=1,('ambiguous control',label)
 return hits[0] if hits else None
def control(component,label,click=False,enabled=True,scroll=False):
 for i in range(24 if scroll else 10):
  first=snapshot(component);a=select(first,label,enabled=enabled)
  if a is not None:
   second=snapshot(component);b=select(second,label,enabled=enabled)
   if b is not None and bbox(a)==bbox(b):
    if click:
     assert enabled and b.get('clickable')=='true';foreground(component);tap(b)
    return b
  if scroll:
   boxes=[bbox(n) for n in first.iter('node') if visible(n) and n.get('class')=='android.widget.ScrollView']
   if len(boxes)==1 and boxes==[bbox(n) for n in snapshot(component).iter('node') if visible(n) and n.get('class')=='android.widget.ScrollView']:
    a,b,c,d=boxes[0];assert d-b>100;foreground(component);adb('shell','input','swipe',str((a+c)//2),str(d-30 if i<12 else b+30),str((a+c)//2),str(b+30 if i<12 else d-30),'450')
  time.sleep(.5)
 raise AssertionError('unique owned control missing: '+label)
def text(component,marker):
 def get():
  root=snapshot(component);return next((n for n in root.iter('node') if visible(n) and marker in n.get('text','')),None)
 return wait_for(get,45)
def field(component):
 def choose(r):
  hits=[n for n in r.iter('node') if visible(n) and n.get('class')=='android.widget.EditText' and n.get('enabled')=='true'];assert len(hits)<=1
  return hits[0] if hits else None
 a=wait_for(lambda:choose(snapshot(component)),30);b=choose(snapshot(component));assert b is not None and bbox(a)==bbox(b)
 return b
def enter(component,value):
 old=field(component);foreground(component);tap(old)
 adb('shell','input','keycombination','113','29')
 adb('shell','input','keyevent','67')
 for i in range(0,len(value),12):adb('shell','input','text',shlex.quote(value[i:i+12]));time.sleep(.12)
 wait_for(lambda:field(component).get('text')==value,15)
 assert field(component).get('text')==value
def get_events():
 raw=adb('logcat','-d','-v','brief','-s','BobVisualQA077:I','BobVisualHostQA077:I').decode('utf-8','replace')
 out=[]
 for line in raw.splitlines():
  m=re.search(r'BobVisualQA077\s*\(\s*(\d+)\): instance=(\d+) generation=(\d+) event=([A-Z0-9_]+)$',line)
  if m:out.append({'pid':int(m[1]),'instance':int(m[2]),'generation':int(m[3]),'event':m[4]});continue
  m=re.search(r'BobVisualHostQA077\s*\(\s*\d+\): (ACCEPT|LOCAL_HOLD|PRE_GUARD_LOADING|PRE_GUARD_CLOSED|PRE_GUARD_HIDDEN|PRE_GUARD_PENDING|PRE_GUARD_OWNER|VISUAL_START|VISUAL_START_ERROR)$',line)
  if m:out.append({'event':'HOST_'+m[1]})
 return out
def event(tag,n=None):
 return wait_for(lambda:next((e for e in reversed(get_events()) if e['event']==tag and (n is None or e.get('generation')==n)),None),30)
def count(tag):return sum(e['event']==tag for e in get_events())
def destroyed(key):
 def yes():
  own=[x['event'] for x in get_events() if (x.get('pid'),x.get('instance'),x.get('generation'))==key]
  return 'CLOSE' in own and own.count('DESTROY')==1
 wait_for(yes,25)

def ime_state():
 # Actual Android InputMethodManagerService observation, never guess from
 # EditText focus. If unavailable/ambiguous, do not send Back.
 raw=adb('shell','dumpsys','input_method').decode('utf-8','replace')
 states=set(re.findall(r'(?<![A-Za-z0-9_])mInputShown=(true|false)(?![A-Za-z0-9_])',raw))
 return next(iter(states))=='true' if len(states)==1 else None
def dismiss_ime_if_visible():
 before=ime_state()
 assert before is not None,'actual IME visibility not confirmed'
 if before:
  foreground(MAIN);adb('shell','input','keyevent','KEYCODE_BACK')
  wait_for(lambda:ime_state() is False,15);foreground(MAIN)
 assert ime_state() is False
 return before
def local_launch(u,prior,n):
 # Exact same owned browser input and explicit local scope observed together
 # with a single enabled visible launch button, twice with unchanged bounds.
 enter(MAIN,u)
 before=dismiss_ime_if_visible()
 def inspect(root):
  fields=[x for x in root.iter('node') if visible(x) and x.get('class')=='android.widget.EditText' and x.get('enabled')=='true']
  assert len(fields)==1 and fields[0].get('text')==u
  scope_node=select(root,LOCAL);launch_node=select(root,LAUNCH)
  assert scope_node is not None and launch_node is not None and launch_node.get('clickable')=='true'
  return [bbox(fields[0]),bbox(scope_node),bbox(launch_node)],launch_node
 start=count('HOST_VISUAL_START');blocked=count('HOST_LOCAL_HOLD');created=count('CREATE')
 expect_trace(n);assert journal()==prior
 a,_=inspect(snapshot(MAIN));b,node=inspect(snapshot(MAIN));assert a==b and ime_state() is False
 foreground(MAIN);tap(node)
 # Retain exact visible refusal, plus independent passive branch, no launch,
 # unchanged history, and zero extra synthetic GET. No assertion weakened.
 text(MAIN,HOLD);event('HOST_LOCAL_HOLD')
 foreground(MAIN);assert count('HOST_LOCAL_HOLD')==blocked+1 and count('HOST_VISUAL_START')==start and count('CREATE')==created
 expect_trace(n);assert journal()==prior;control(MAIN,LOCAL)
 checkpoints.append({'phase':phase,'ime_was_visible':before,'ime_hidden_verified':True,'exact_field_scope_button_reobserved':True,'visible_hold':True,'passive_local_hold_branch':True,'trace_length':n})
def bounded_diagnostic(error,initial):
 # Fixed safe QA labels only: never export raw dumpsys, TextView contents,
 # unrecognized URLs, keys, or XML. Unknown text is represented by length/hash.
 import hashlib
 known={LOCAL:'LOCAL_SCOPE',STANDARD:'STANDARD_SCOPE',LAUNCH:'VISUAL_LAUNCH',HOLD:'LOCAL_HOLD_TEXT','Internet Boba':'BROWSER_PANEL','Tryb lokalny WWW i następnej wiadomości. Zachowane cytaty pozostają dostępne.':'SCOPE_LOCAL_STATUS','Wpisz adres publicznej strony lub wybierz źródło wyszukiwania.':'INITIAL_STATUS','Nie udało się otworzyć wizualnej przeglądarki.':'VISUAL_START_ERROR','Nie potwierdzono bieżącego wybranego adresu.':'RETURN_HOLD'}
 d={'phase':phase,'error_class':type(error).__name__}
 try:
  components=resumed();d['foreground']='MAIN' if components=={MAIN} else 'VISUAL' if components=={VISUAL} else 'OTHER_OR_UNKNOWN'
  d['ime_visible']=ime_state()
  if d['foreground']=='MAIN':
   r=snapshot(MAIN);rows=[]
   for n in r.iter('node'):
    if not visible(n):continue
    value=n.get('text','');cls=n.get('class','');role=known.get(value)
    if cls=='android.widget.EditText':role='EXPECTED_A' if value==F.A else 'EXPECTED_B' if value==F.B else 'OTHER_FIELD'
    elif cls=='android.widget.TextView' and value and not role:role='UNKNOWN_TEXTVIEW'
    if role:
     row={'role':role,'class':cls,'enabled':n.get('enabled',''),'bounds':bbox(n)}
     if role in ('UNKNOWN_TEXTVIEW','OTHER_FIELD'):row.update(text_length=len(value),text_sha256=hashlib.sha256(value.encode()).hexdigest())
     rows.append(row)
   d['owned_visible_nodes']=rows[:40]
 except Exception as exc:d['observation_error']=type(exc).__name__
 try:
  ev=get_events();d['host_branches']=[e['event'] for e in ev if e['event'].startswith('HOST_')][-24:]
  d['renderer_create_count']=sum(e['event']=='CREATE' for e in ev);d['return_count']=sum(e['event']=='RETURN' for e in ev)
  tr=observed();d.update(trace_count=len(tr),trace_matches_locked_prefix=tr==F.EXPECTED[:len(tr)])
  j=journal();d.update(history_count=len(j),matches_initial_history=j==initial)
 except Exception as exc:d['state_observation_error']=type(exc).__name__
 (proof/'visual-handoff077-bounded-failure.txt').write_text(json.dumps(d,sort_keys=True,indent=2),encoding='utf-8')
def body_visible(title):
 # Actual accessibility body under the sole real WebView, not an app status
 # label or observer string. No synthetic WebView interface is installed.
 def scan():
  root=snapshot(VISUAL);views=[n for n in root.iter('node') if visible(n) and n.get('class')=='android.webkit.WebView']
  assert len(views)<=1
  if len(views)!=1:return None
  nodes=[n for n in views[0].iter('node') if visible(n) and (n.get('text')==title or n.get('content-desc')==title)]
  if not nodes:return None
  return {'title':title,'webview_bounds':bbox(views[0]),'body_bounds':bbox(nodes[0]),'actual_accessibility':True}
 return wait_for(scan,50)
def ready(title,idx,trace_count):
 ready_foreground(VISUAL);v=body_visible(title);control(VISUAL,'Do Boba');expect_trace(trace_count)
 # Native callback observation is independent of visual tree: READY may
 # initially report title code0 if browser title is not yet committed.
 wanted='READY_TITLE_'+str(idx)
 events=get_events();r=[e for e in events if e['event'].startswith('READY_TITLE_')]
 assert r,r
 last=r[-1];assert last['event'] in (wanted,'READY_TITLE_0')
 key=(last['pid'],last['instance'],last['generation'])
 same=[e['event'] for e in events if (e.get('pid'),e.get('instance'),e.get('generation'))==key]
 assert 'CREATE' in same and 'SERVE' in same and 'FINISH_CALLBACK' in same and same.index('CREATE')<same.index('SERVE')<same.index(last['event'])
 checkpoints.append({'phase':phase,'body':v,'ready':last,'trace_length':trace_count})
 return key
def journal():
 def check(*args):return subprocess.run(['adb','shell','run-as',pkg,*args],capture_output=True,timeout=40)
 assert check('test','-d','.').returncode==0
 prefs=('shared_prefs/private_agent.xml','shared_prefs/private_agent.xml.bak')
 absent=[check('test','-e',x) for x in prefs]
 assert all(r.returncode in (0,1) and not r.stdout and not r.stderr for r in absent)
 if all(r.returncode==1 for r in absent):return []
 raw=adb('exec-out','run-as',pkg,'cat',prefs[0]);r=ET.fromstring(raw);assert r.tag=='map'
 v=r.find("string[@name='chat_history']");return json.loads(v.text) if v is not None else []
def open_www():
 ready_foreground(MAIN);control(MAIN,'Przeglądarka Boba',True);text(MAIN,'Internet Boba')
def scope(mode):
 root=snapshot(MAIN)
 if select(root,mode) is None:
  control(MAIN,STANDARD if mode==LOCAL else LOCAL,True);control(MAIN,mode)
def open_visual(u):
 enter(MAIN,u);control(MAIN,LAUNCH,True)
def confirm_text(url,body,n):
 ready_foreground(MAIN);text(MAIN,'Odczyt gotowy.');text(MAIN,body);expect_trace(n);assert field(MAIN).get('text')==url
def share(url,body,prior):
 control(MAIN,'Do rozmowy',True);wait_for(lambda:len(journal())==len(prior)+2,30)
 a=journal();assert a[-2]['content']=='Przenieś do rozmowy odczyt: '+url and a[-1]['role']=='assistant'
 assert a[-1]['anchor']['url']==url and body in a[-1]['anchor']['excerpts'];return a
def clear_history(prior):
 control(MAIN,'Narzędzia i ustawienia',True);control(MAIN,'Wyczyść historię rozmowy',True,scroll=True);text(MAIN,'Wyczyścić rozmowę?')
 def positive(root):
  title=[n for n in root.iter('node') if visible(n) and n.get('resource-id')=='android:id/alertTitle' and n.get('text')=='Wyczyścić rozmowę?']
  buttons=[n for n in root.iter('node') if visible(n) and n.get('resource-id')=='android:id/button1' and n.get('text','').casefold()=='wyczyść' and n.get('enabled')=='true' and n.get('clickable')=='true']
  return buttons[0] if len(title)==len(buttons)==1 else None
 a=wait_for(lambda:positive(snapshot(MAIN)),15);b=positive(snapshot(MAIN));assert b is not None and bbox(a)==bbox(b) and journal()==prior
 foreground(MAIN);tap(b);wait_for(lambda:journal()==[],30);control(MAIN,'Czat',True)
# No active Android default network: isolated emulator guest airplane mode +
# Wi-Fi/cellular off verified before executing any fixture. adb reverse works
# via local transport; no Internet connection is needed by cached WebView.
def disconnected():
 value=adb('shell','dumpsys','connectivity').decode('utf-8','replace')
 lines=[x.strip() for x in value.splitlines() if 'Active default network:' in x]
 return len(lines)==1 and lines[0].split(':',1)[1].strip().casefold() in ('none','null')
with serverlog.open('w') as stream:
 server=subprocess.Popen([sys.executable,str(Path(F.__file__)),str(trace)],stdout=stream,stderr=subprocess.STDOUT)
 reverse=False;initial=None
 try:
  wait_for(lambda:serverlog.read_text().startswith('READY ') and server.poll() is None,10)
  adb('shell','cmd','connectivity','airplane-mode','enable');adb('shell','svc','wifi','disable');adb('shell','svc','data','disable')
  assert adb('shell','settings','get','global','airplane_mode_on').strip()==b'1'
  wait_for(disconnected,30);adb('reverse','tcp:'+str(F.PORT),'tcp:'+str(F.PORT));reverse=True
  adb('shell','am','start','-W','-n',MAIN);ready_foreground(MAIN);text(MAIN,'Bob AI');expect_trace(0);initial=journal();assert initial==[]
  phase='local_visual_held';open_www();scope(LOCAL);local_launch(F.A,initial,0);assert count('CREATE')==0
  phase='first_visual';scope(STANDARD);open_visual(F.A);first=ready(F.A_VIS[0],1,1)
  phase='same_url_reload';control(VISUAL,'Odśwież',True);second=ready(F.A_VIS[1],2,2)
  assert first[:2]==second[:2] and first[2]!=second[2]
  e=get_events();old_destroy=next(i for i,x in enumerate(e) if (x.get('pid'),x.get('instance'),x.get('generation'))==first and x['event']=='DESTROY')
  new_create=next(i for i,x in enumerate(e) if (x.get('pid'),x.get('instance'),x.get('generation'))==second and x['event']=='CREATE')
  assert old_destroy<new_create
  phase='hidden_resume';returns=count('RETURN');accepts=count('HOST_ACCEPT');pauses=count('PAUSE')
  foreground(VISUAL);adb('shell','input','keyevent','KEYCODE_HOME');wait_for(lambda:not ({MAIN,VISUAL}&resumed()),25);wait_for(lambda:count('PAUSE')>pauses,25)
  expect_trace(2);assert count('RETURN')==returns and count('HOST_ACCEPT')==accepts
  adb('shell','am','start','-W','-f','0x10200000','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER','-n',MAIN);ready_foreground(VISUAL)
  assert body_visible(F.A_VIS[1])['actual_accessibility'];control(VISUAL,'Do Boba');expect_trace(2);assert count('RETURN')==returns
  phase='failed_navigation';enter(VISUAL,F.F);control(VISUAL,'Idź',True);text(VISUAL,'Nie udało się otworzyć:');event('FETCH_FAIL');control(VISUAL,'Do Boba',enabled=False);expect_trace(3);assert count('RETURN')==returns
  phase='actual_renderer_error';enter(VISUAL,F.R);control(VISUAL,'Idź',True);event('INJECT_503');event('HTTP_ERROR_503');event('RENDER_FAIL');text(VISUAL,'Błąd wyświetlania strony:');control(VISUAL,'Do Boba',enabled=False);expect_trace(4)
  assert count('RETURN')==returns and count('HOST_ACCEPT')==accepts
  phase='explicit_reopen';enter(VISUAL,F.A);control(VISUAL,'Idź',True);third=ready(F.A_VIS[2],3,5);assert third[:2]==first[:2] and third[2] not in (first[2],second[2])
  phase='fresh_text_handoff_A';control(VISUAL,'Do Boba',True);confirm_text(F.A,F.A_TEXT,6);destroyed(third);assert count('RETURN')==1 and count('HOST_ACCEPT')==1 and journal()==initial
  a=share(F.A,F.A_TEXT,initial);expect_trace(6)
  phase='back_cancel';open_www();scope(STANDARD);open_visual(F.A);fourth=ready(F.A_VIS[3],4,7)
  assert fourth[:2]!=first[:2];foreground(VISUAL);adb('shell','input','keyevent','KEYCODE_BACK');ready_foreground(MAIN);text(MAIN,F.A_TEXT);destroyed(fourth)
  expect_trace(7);assert count('RETURN')==count('HOST_ACCEPT')==1 and journal()==a
  phase='owner_reset';control(MAIN,'Czat',True);clear_history(a);assert journal()==[];open_www();scope(LOCAL);local_launch(F.B,[],7);assert count('HOST_ACCEPT')==1
  phase='new_owner_visual';scope(STANDARD);open_visual(F.B);bkey=ready(F.B_VIS,5,8);assert bkey[:2] not in (first[:2],fourth[:2])
  phase='fresh_text_handoff_B';control(VISUAL,'Do Boba',True);confirm_text(F.B,F.B_TEXT,9);destroyed(bkey);assert count('RETURN')==count('HOST_ACCEPT')==2
  final=share(F.B,F.B_TEXT,[]);expect_trace(9);assert final[-1]['anchor']['url']==F.B and F.A_TEXT not in final[-1]['content'] and disconnected()
  events=get_events()
  # Every observed stale callback is classified in the actual event trace;
  # no callback is manufactured, and absence is expressly not race proof.
  destroyed=set();created=set();ready_keys=set();injected=set();late=[];latest={};superseded=[]
  for e in events:
   k=(e.get('pid'),e.get('instance'),e.get('generation'))
   if e['event']=='BEGIN':latest[k[:2]]=k[2]
   if e['event']=='CREATE':assert k not in created;created.add(k)
   if e['event']=='DESTROY':assert k in created and k not in destroyed;destroyed.add(k)
   if e['event']=='INJECT_503':injected.add(k)
   if e['event']=='FINISH_CALLBACK' and k in destroyed:late.append(k)
   if e['event']=='FINISH_CALLBACK' and k[2]<latest.get(k[:2],k[2]):superseded.append(k)
   if e['event'].startswith('READY_TITLE_'):assert k not in destroyed and k not in ready_keys,'retired or duplicate renderer became ready';ready_keys.add(k)
  assert len(created)==6 and created==destroyed and len(ready_keys)==5 and len(injected)==1 and injected.isdisjoint(ready_keys)
  (proof/'visual-handoff077-evidence.txt').write_text(json.dumps({'actual_android_ui':True,'actual_webview_accessibility':True,'exact_GET':observed(),'render_error_was_injected_response_status':503,'actual_render_error_callback':True,'same_url_reload_distinct_generation':True,'prior_destroy_before_create':True,'all_six_created_renderers_destroyed':True,'render_error_not_ready':True,'actual_late_retired_finish_observed':bool(late),'actual_superseded_finish_observed':bool(superseded),'managed_stale_callback_separate':True,'home_pause_resume_zero_GET':True,'local_only_extra_GET':0,'owner_history_clear_and_new_visual':True,'back_cancel_no_text_GET':True,'fresh_text_anchors':[a[-1]['anchor'],final[-1]['anchor']],'default_network_absent':True,'checkpoints':checkpoints,'events':events},ensure_ascii=False,indent=2),encoding='utf-8')
  print('PASS actual Android WebView same URL reload, failed navigation, actual injected-503 callback, explicit reopen, fresh URI-only text reads, local/hidden/back/reset exact scope, nine synthetic GET.',flush=True)
 except Exception as error:
  bounded_diagnostic(error,initial);raise
 finally:
  if reverse:adb('reverse','--remove','tcp:'+str(F.PORT))
  server.terminate();server.wait(timeout=10)
