"""QA-only synthetic private PNG history, inert on normal disposable runs."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text(encoding="utf-8")
def add(needle,content):
    global s
    assert s.count(needle)==1,needle
    s=s.replace(needle,needle+content)
assert "QA preview suspend only 065" not in s
needle='''        renderChat();refreshChatActions();
'''
new='''        // QA preview suspend only 065
        if(qaPreview065()&&!new File(getFilesDir(),"qa-preview-seeded").isFile()){
            android.graphics.Bitmap image=android.graphics.Bitmap.createBitmap(1536,1536,android.graphics.Bitmap.Config.ARGB_8888);
            try{
                chatHistory=new JSONArray();
                for(int i=0;i<4;i++){
                    image.eraseColor(0xff447700|i);
                    ByteArrayOutputStream out=new ByteArrayOutputStream();
                    if(!image.compress(android.graphics.Bitmap.CompressFormat.PNG,100,out))throw new IOException("Synthetic PNG");
                    String name=ChatMedia.save(chatMediaDir(),out.toByteArray());
                    chatHistory=ChatProtocol.append(chatHistory,"user","QA obraz "+i);
                    chatHistory=ChatProtocol.append(chatHistory,"assistant","QA wynik "+i);
                    ChatMedia.attach(chatHistory.getJSONObject(chatHistory.length()-1),name,null);
                }
                prefs.edit().putString("chat_history",chatHistory.toString()).commit();
                new File(getFilesDir(),"qa-preview-seeded").createNewFile();
            }catch(Exception e){throw new RuntimeException(e);}finally{image.recycle();}
        }
'''+needle
assert s.count(needle)==1;s=s.replace(needle,new)
needle='''    private boolean previewMemoryLow065(){'''
new='''    private boolean qaPreview065(){return new File(getFilesDir(),"qa-previewsuspend").isFile();}
    private int qaAttachedPreviews065(View view){
        if(view instanceof android.widget.ImageView&&"Wygenerowany obraz".contentEquals(view.getContentDescription()==null?"":view.getContentDescription())&&view.getVisibility()==View.VISIBLE&&((android.widget.ImageView)view).getDrawable()!=null)return 1;
        if(!(view instanceof android.view.ViewGroup))return 0;
        android.view.ViewGroup group=(android.view.ViewGroup)view;int count=0;
        for(int i=0;i<group.getChildCount();i++)count+=qaAttachedPreviews065(group.getChildAt(i));
        return count;
    }
    private void qaPreviewState065(String event){
        if(qaPreview065())android.util.Log.i("BobPreviewQA",event+" cache="+chatPreviews.cachedBytes()+" open="+chatPreviews.openedCount()+" deferred="+chatPreviews.deferredCount()+" attached="+qaAttachedPreviews065(chatPanel));
    }
'''+needle+'''
        if(qaPreview065())return new File(getFilesDir(),"qa-preview-low").isFile();
'''
assert s.count(needle)==1;s=s.replace(needle,new)
old='''    private void suspendChatPreviews065(){chatPreviews.suspendViews();}'''
new='''    private void suspendChatPreviews065(){chatPreviews.suspendViews();qaPreviewState065("suspend");}'''
assert s.count(old)==1;s=s.replace(old,new)
old='''    private void resumeChatPreviews065(){if(chatPreviewVisible065()&&!previewMemoryLow065())chatPreviews.resumeViews();}'''
new='''    private void resumeChatPreviews065(){if(chatPreviewVisible065()&&!previewMemoryLow065())chatPreviews.resumeViews();qaPreviewState065("resume");}'''
assert s.count(old)==1;s=s.replace(old,new)
old='''    private void showTools(){hideKeyboard();if(browserPage!=null)browserPage.setVisibility(View.GONE);chatPage.setVisibility(View.GONE);suspendChatPreviews065();toolsScroll.setVisibility(View.VISIBLE);}'''
new='''    private void showTools(){hideKeyboard();if(browserPage!=null)browserPage.setVisibility(View.GONE);chatPage.setVisibility(View.GONE);suspendChatPreviews065();toolsScroll.setVisibility(View.VISIBLE);
        if(qaPreview065()&&!new File(getFilesDir(),"qa-preview-hidden-added").isFile())try{
            new File(getFilesDir(),"qa-preview-hidden-added").createNewFile();
            chatAppend("assistant","QA wynik podczas ukrytego czatu");
        }catch(IOException e){throw new RuntimeException(e);}
    }'''
assert s.count(old)==1;s=s.replace(old,new)
needle='''        renderedHistory065=chatHistory;
        refreshChatActions();showLatestReply();
    }
'''
new='''        renderedHistory065=chatHistory;
        refreshChatActions();showLatestReply();
        qaPreviewState065("render");
    }
'''
assert s.count(needle)==1;s=s.replace(needle,new)
needle='    @Override public void onTrimMemory(int level){\n        super.onTrimMemory(level);'
assert s.count(needle)==1
s=s.replace(needle,needle+'\n        if(qaPreview065())android.util.Log.i("BobPreviewQA","trim level="+level+" appHidden="+appHidden+" visible="+chatPreviewVisible065());')
p.write_text(s,encoding="utf-8")
