"""PROPOSED QA-only provider cut. Must apply only to disposable emulator copy."""
from pathlib import Path
import os,sys
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1'
p=Path(sys.argv[1])/'src/pl/localagent/ai/PublicWeb.java'
s=p.read_text()
old='static void checkCooldown(String host)throws IOException{TurnCeiling071.require(TurnCeiling071.Effect.PUBLIC_READ);'
new=old+'if(qaPublicCut071()){android.util.Log.i("BobCeiling071","QA_PUBLIC_ENTER");throw new IOException("QA transport cut");}'
assert s.count(old)==1
# Non-constant helper ensures javac does not reject unreachable original method.
s=s.replace(old,new).replace('    static String cooldownKey(', '    private static boolean qaPublicCut071(){return true;}\n    static String cooldownKey(',1)
p.write_text(s)

# Visual browser runs in a separate Activity/process. Test-only cutoff before
# its own resolver; the standard explicit action should reach this marker.
p=Path(sys.argv[1])/'src/pl/localagent/ai/VisualWebFetch.java'
s=p.read_text();old='static Result get(String address,VisualWebPolicy.Budget budget,boolean page,String requiredHost)throws Exception {'
new=old+'if(qaVisualCut071()){android.util.Log.i("BobCeiling071","QA_VISUAL_ENTER");throw new java.io.IOException("QA visual transport cut");}'
assert s.count(old)==1
s=s.replace(old,new).replace(' static Result get(String address,VisualWebPolicy.Budget budget,boolean page)throws Exception{',' private static boolean qaVisualCut071(){return true;}\n static Result get(String address,VisualWebPolicy.Budget budget,boolean page)throws Exception{',1)
p.write_text(s)
