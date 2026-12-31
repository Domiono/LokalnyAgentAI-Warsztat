"""QA APK ONLY: actual process death after committed receipt/checkpoint before chat publication."""
import os,sys,pathlib
assert os.environ.get('BOB_QA_ORPHAN_INJECT')=='1','disposable QA build only'
p=pathlib.Path(sys.argv[1]);s=p.read_text()
# One method-specific replacement, not global text substitution.
def inject_method(start,end,marker,phase,condition):
 global s
 a=s.index(start);b=s.index(end,a);part=s[a:b];assert part.count(marker)==1,(phase,part.count(marker))
 injection='if("'+phase+'".equals(getIntent().getStringExtra("qa_orphan070"))&&'+condition+'){android.os.Process.killProcess(android.os.Process.myPid());return;}'
 s=s[:a]+part.replace(marker,injection+marker)+s[b:]
inject_method('private void runDerivedFollow068(', 'private void runDerivedGoal068(', 'chatAppendAnchor(done.text,null,done.anchor);','follow','done.text.contains("Zapisano nową kopię PNG")')
inject_method('private void runDerivedGoal068(', 'private void runNaturalChart069(', 'chatAppendAnchor(done.text,null,done.anchor);','png','done.text.contains("Zapisano nową kopię PNG")')
inject_method('private void runGoal068(', 'private ResearchStop059 publicPilotActive070;', 'chatAppendAnchor(done.text,null,done.anchor);','goal','done.text.contains("2/2 ma odczyt")')
a=s.index('host.revisionWriter=');b=s.index('result=GoalFlow068.run(history,action,host);',a)
part=s[a:b];marker='if(prefs.edit().putString(GoalFlow068.SCOPE_KEY,scopeNext).putString(GoalRunner068.KEY,rowNext).commit())return true;'
assert part.count(marker)==1
part=part.replace(marker,'if(prefs.edit().putString(GoalFlow068.SCOPE_KEY,scopeNext).putString(GoalRunner068.KEY,rowNext).commit()){if("revision".equals(getIntent().getStringExtra("qa_orphan070")))android.os.Process.killProcess(android.os.Process.myPid());return true;}')
s=s[:a]+part+s[b:];p.write_text(s)
