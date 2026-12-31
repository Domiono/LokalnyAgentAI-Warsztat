"""Disposable UI fixture records actual engine state at pre-compute boundary."""
import os,sys
from pathlib import Path
assert os.environ.get('BOB_TEST_ONLY')=='1' and sys.argv[1:]==['--test-only']
p=Path(__file__).resolve().parents[1]/'bob-android/src/pl/localagent/ai/MainActivity.java';s=p.read_text()
needle='MaterialProtocol.validate(recipe);releaseTextForHeavyLocal068(HeavyLocalWork068.largeMaterial(n));'
assert s.count(needle)==1
p.write_text(s.replace(needle,needle+'''
        if(qaLight067()){
            android.util.Log.i("BobLightQA","material boundary n="+n+" engine="+(engine==null?"null":engine.isAlive()));
            if(n==256&&(engine==null||!engine.isAlive())||n==1024&&engine!=null)throw new IOException("QA wrong heavy boundary");
        }
'''))
