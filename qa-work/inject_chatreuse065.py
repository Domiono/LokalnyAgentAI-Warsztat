"""QA-only plain history + actual view identity assertion."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text(encoding="utf-8")
assert "QA chat reuse only 065" not in s
needle='''        renderChat();refreshChatActions();
'''
new='''        // QA chat reuse only 065.
        if(qaReuse065()&&!new File(getFilesDir(),"qa-reuse-seeded").isFile()){
            try{
                chatHistory=new JSONArray();
                for(int i=0;i<24;i++)chatHistory=ChatProtocol.append(chatHistory,i%2==0?"user":"assistant","QA tekst "+i);
                prefs.edit().putString("chat_history",chatHistory.toString()).commit();
                new File(getFilesDir(),"qa-reuse-seeded").createNewFile();
            }catch(Exception e){throw new RuntimeException(e);}
        }
'''+needle
assert s.count(needle)==1;s=s.replace(needle,new)
needle='''    private boolean previewMemoryLow065(){'''
new='''    private boolean qaReuse065(){return new File(getFilesDir(),"qa-chatreuse").isFile();}
'''+needle+'''
        if(qaReuse065())return false;
'''
assert s.count(needle)==1;s=s.replace(needle,new)
needle='''        if(drop<0)return false;'''
new=needle+'''
        View[] qaKeep065=null;
        if(qaReuse065()){
            qaKeep065=new View[chatPanel.getChildCount()-drop];
            for(int i=0;i<qaKeep065.length;i++)qaKeep065[i]=chatPanel.getChildAt(i+drop);
        }
'''
assert s.count(needle)==1;s=s.replace(needle,new)
needle='''        appendTextBubble065("user".equals(row.optString("role")),row.optString("content"));
        renderedHistory065=chatHistory;'''
new='''        appendTextBubble065("user".equals(row.optString("role")),row.optString("content"));
        if(qaKeep065!=null){
            for(int i=0;i<qaKeep065.length;i++)if(qaKeep065[i]!=chatPanel.getChildAt(i))throw new AssertionError("Unexpected view rebuild");
            android.util.Log.i("BobReuseQA","reuse kept="+qaKeep065.length+" drop="+drop+" children="+chatPanel.getChildCount());
        }
        renderedHistory065=chatHistory;'''
assert s.count(needle)==1;s=s.replace(needle,new)
needle='''    private void showLatestReply(){'''
new='''    private void qaReuseFull065(){
        if(!qaReuse065())return;
        int prior=0,latest=0;
        for(int i=Math.max(0,chatHistory.length()-24);i<chatHistory.length();i++){
            JSONObject row=chatHistory.optJSONObject(i),anchor=row==null?null:row.optJSONObject("anchor");
            if(anchor!=null&&"tool_catalog058".equals(anchor.optString("kind"))){
                View v=chatPanel.getChildAt(i-Math.max(0,chatHistory.length()-24));
                int controls=v instanceof LinearLayout?((LinearLayout)v).getChildCount()-1:-1;
                if(i==chatHistory.length()-1)latest=controls;else prior=controls;
            }
        }
        android.util.Log.i("BobReuseQA","full children="+chatPanel.getChildCount()+" catalogLatest="+latest+" catalogPrior="+prior);
    }
'''+needle
assert s.count(needle)==1;s=s.replace(needle,new)
needle='''        renderedHistory065=chatHistory;
        refreshChatActions();showLatestReply();
    }
'''
new='''        renderedHistory065=chatHistory;
        refreshChatActions();showLatestReply();qaReuseFull065();
    }
'''
if s.count(needle)==1:s=s.replace(needle,new)
else:
    needle=needle.replace("        refreshChatActions();showLatestReply();\n","        refreshChatActions();showLatestReply();\n        qaPreviewState065(\"render\");\n")
    new=new.replace("        refreshChatActions();showLatestReply();qaReuseFull065();\n","        refreshChatActions();showLatestReply();qaReuseFull065();\n        qaPreviewState065(\"render\");\n")
    assert s.count(needle)==1;s=s.replace(needle,new)
p.write_text(s,encoding="utf-8")
