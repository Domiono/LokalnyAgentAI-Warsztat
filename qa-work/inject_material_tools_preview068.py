"""QA-only actual material ImageView reference/bitmap allocation trace; no product changes."""
import os,sys,shutil
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
root=Path(__file__).resolve().parents[1];src=root/"bob-android/src/pl/localagent/ai"
p=src/"MainActivity.java";s=p.read_text()
shutil.copy2(root/"bob-android/TestMaterialToolsPreview068.java",src/"TestMaterialToolsPreview068.java")
a='    private boolean materialToolsVisible068(){'
b='''    private void qaMaterialPreview068(String stage){
        if(!new File(getFilesDir(),"qa-materialpreview068").isFile())return;
        android.graphics.drawable.Drawable d=materialPreviewView==null?null:materialPreviewView.getDrawable();
        int bytes=d instanceof android.graphics.drawable.BitmapDrawable?((android.graphics.drawable.BitmapDrawable)d).getBitmap().getAllocationByteCount():0;
        android.util.Log.i("BobMaterialPreviewQA",stage+" attached="+bytes+" source="+(materialToolsSource068!=null));
    }
'''+a
assert s.count(a)==1;s=s.replace(a,b)
a='''        materialToolsSuppressed068=true;
        if(materialPreviewView!=null)materialPreviewView.setImageDrawable(null);
    }'''
b=a[:-1]+'''    qaMaterialPreview068("suspend");
    }'''
assert s.count(a)==1;s=s.replace(a,b)
a='''        else{image.recycle();if(materialPreviewView!=null)materialPreviewView.setImageDrawable(null);}
    }'''
b='''        else{image.recycle();if(materialPreviewView!=null)materialPreviewView.setImageDrawable(null);}
        qaMaterialPreview068("select recycled="+image.isRecycled());
    }'''
assert s.count(a)==1;s=s.replace(a,b)
p.write_text(s)
