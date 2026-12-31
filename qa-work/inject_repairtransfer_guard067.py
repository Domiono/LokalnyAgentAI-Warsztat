"""QA only: remove synthetic saved tests after undo prep but before late evidence gate."""
import pathlib,sys
p=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "bob-android/src/pl/localagent/ai/MainActivity.java")
s=p.read_text()
needle="            final Uri target=u;\n            try{verifyAssetRepair061(p);}"
assert s.count(needle)==1
s=s.replace(needle,"""            final Uri target=u;
            if("cost.py".equals(p.repairTransfer067)&&"total.py".equals(p.path)&&p.text.contains("a * b + 7")){
                if(!prefs.edit().putString(ExampleMemory059.KEY,"{}").commit())throw new IOException("Synthetic fixture unavailable");
            }
            try{verifyAssetRepair061(p);}""")
p.write_text(s)
