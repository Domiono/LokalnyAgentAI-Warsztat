"""QA-only UI hook exercising real Android request transport through adb reverse.
No model download or modification of saved profile. Disposable synthetic history.
"""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text(encoding="utf-8")
needle='''        final PoliteRead066.Normalized readRequest066=PoliteRead066.normalize(text);'''
insert='''        // QA structured context only 066
        if(new File(getFilesDir(),"qa-structuredcontext066").isFile()&&text.startsWith("QA structured ")){
            hideKeyboard();chatInput.setText("");chatAppend("user",text);
            if(engine!=null||apiKey!=null){chatReply("QA expected stopped model");return;}
            job("QA test lokalnego kontekstu",()->{
                File previous=model;int oldPort=port;String oldKey=apiKey;
                try{
                    model=new File(getFilesDir(),ModelProfiles.THREE.filename);port=39861;apiKey="qa-structured";
                    JSONObject body=new JSONObject().put("model","local").put("messages",new JSONArray().put(new JSONObject().put("role","user").put("content",text+"\\nvalue = 1\\n"))).put("max_tokens",1600).put("response_format",new JSONObject().put("type","json_object"));
                    JSONObject result=request("http://127.0.0.1:"+port+"/v1/chat/completions",body,true);
                    chatReply("QA gotowy wynik: "+result.getJSONArray("choices").getJSONObject(0).getJSONObject("message").getString("content"));
                }catch(Exception e){chatReply(e.getMessage());}
                finally{model=previous;port=oldPort;apiKey=oldKey;}
            });return;
        }
'''
# Snapshot the two real saved profile keys from Android SharedPreferences
# on cold UI creation. Fresh installs may legitimately have no XML file.
profile_needle='''        prefs=getSharedPreferences("private_agent",MODE_PRIVATE);workshop=new WorkshopSetup(this);'''
profile_snapshot='''
        if(new File(getFilesDir(),"qa-structuredcontext066").isFile()){
            try{
                JSONObject saved=new JSONObject();
                for(String key:new String[]{"selected_model","use7b"})if(prefs.contains(key))saved.put(key,prefs.getAll().get(key));
                try(FileOutputStream file=new FileOutputStream(new File(getFilesDir(),"qa-structured-profile-before066.json"))){
                    file.write(saved.toString().getBytes(StandardCharsets.UTF_8));file.getFD().sync();
                }
            }catch(Exception e){throw new RuntimeException(e);}
        }
'''
assert s.count(profile_needle)==1
s=s.replace(profile_needle,profile_needle+profile_snapshot)
# Use an existing single, stable early chatSend route.
assert s.count(needle)==1 and "QA structured context only 066" not in s
p.write_text(s.replace(needle,insert+needle),encoding="utf-8")
