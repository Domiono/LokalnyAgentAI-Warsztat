"""Disposable-only instrumentation for actual UI old-scope replay and exact source-read counts.
No change to the selected tool's authorization/guard itself. No raw source/URI/token logs.
"""
import os,pathlib,sys,hashlib
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1"
root=pathlib.Path(sys.argv[1]).resolve(strict=True);java=root/"bob-android/src/pl/localagent/ai"
p=java/"MainActivity.java";s=p.read_text(encoding="utf8")
def replace(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
replace("    private LocalDiagnosticChoice072 localDiagnosticChoice072;","""    private LocalDiagnosticChoice072 localDiagnosticChoice072;
    private LocalDiagnosticChoice072 qaPreviousMenu072,qaLastMenu072,qaUsedMenu072;
    private JSONArray qaPreviousHistory072,qaLastHistory072,qaUsedHistory072;
    private Uri qaPreviousFolder072,qaLastFolder072,qaUsedFolder072;
    private int qaProjectPicker072;""")
replace("final LocalDiagnosticChoice072 ticket=new LocalDiagnosticChoice072(scope,android.os.SystemClock.elapsedRealtime());localDiagnosticChoice072=ticket;","""final LocalDiagnosticChoice072 ticket=new LocalDiagnosticChoice072(scope,android.os.SystemClock.elapsedRealtime());localDiagnosticChoice072=ticket;
        qaPreviousMenu072=qaLastMenu072;qaPreviousHistory072=qaLastHistory072;qaPreviousFolder072=qaLastFolder072;
        qaLastMenu072=ticket;qaLastHistory072=history;qaLastFolder072=folder;""")
replace('starterPanel.addView(chatButton("Nie teraz",v->{if(v.isAttachedToWindow())chooseLocalDiagnostic072(ticket,history,folder,false);}));','''starterPanel.addView(chatButton("Nie teraz",v->{if(v.isAttachedToWindow())chooseLocalDiagnostic072(ticket,history,folder,false);}));
        if(qaPreviousMenu072!=null)starterPanel.addView(chatButton("QA: ponów stary wybór",v->chooseLocalDiagnostic072(qaPreviousMenu072,qaPreviousHistory072,qaPreviousFolder072,true)));
        if(qaUsedMenu072!=null)starterPanel.addView(chatButton("QA: ponów wykorzystany wybór",v->chooseLocalDiagnostic072(qaUsedMenu072,qaUsedHistory072,qaUsedFolder072,true)));''')
replace('if(localDiagnosticChoice072==ticket)localDiagnosticChoice072=null;showChatStatus(LocalDiagnosticChoice072.HOLD);return;}', 'if(localDiagnosticChoice072==ticket)localDiagnosticChoice072=null;android.util.Log.i("BobLocalTool072","held");showChatStatus(LocalDiagnosticChoice072.HOLD);return;}')
replace('localDiagnosticChoice072=null;starterPanel.removeAllViews();starterPanel.setVisibility(View.GONE);if(!inspect)return;', '''localDiagnosticChoice072=null;starterPanel.removeAllViews();starterPanel.setVisibility(View.GONE);if(!inspect)return;
        qaUsedMenu072=ticket;qaUsedHistory072=history;qaUsedFolder072=folder;''')
replace('Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);i.addFlags(','''Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);i.putExtra(DocumentsContract.EXTRA_INITIAL_URI,DocumentsContract.buildDocumentUri("com.android.externalstorage.documents","primary:Documents/"+((qaProjectPicker072++%2)==0?"BobQA":"BobQA2")));i.addFlags(''')
p.write_bytes(s.encode("utf8"))
p=java/"PythonCallHost072.java";s=p.read_text(encoding="utf8")
replace("guard.check();ImportAuditScan068.Index first=listing.list();","android.util.Log.i(\"BobLocalTool072\",\"scan\");guard.check();ImportAuditScan068.Index first=listing.list();")
replace("byte[] raw=reader.read(first.ids.get(p));",'android.util.Log.i("BobLocalTool072","read:"+p);byte[] raw=reader.read(first.ids.get(p));')
replace("if(!Arrays.equals(marks.get(p),reader.read(live.ids.get(p))))",'android.util.Log.i("BobLocalTool072","read:"+p);if(!Arrays.equals(marks.get(p),reader.read(live.ids.get(p))))')
p.write_bytes(s.encode("utf8"))
for name in ("MainActivity.java","PythonCallHost072.java"):
 p=java/name;print(hashlib.sha256(p.read_bytes()).hexdigest(),name)
