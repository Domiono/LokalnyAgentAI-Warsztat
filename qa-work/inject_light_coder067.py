"""QA-only synthetic tiny pinned files/RAM and real sleep children; no inference claim."""
import os,sys
from pathlib import Path
assert os.environ.get("BOB_TEST_ONLY")=="1" and sys.argv[1:]==["--test-only"]
p=Path(__file__).resolve().parents[1]/"bob-android/src/pl/localagent/ai/MainActivity.java"
s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
old='''        model=new File(getFilesDir(),ModelProfiles.selected(prefs.getString("selected_model",null),prefs.getBoolean("use7b",false)));'''
replace(old,'''        if(qaLight067()){
            try{
                if(!prefs.contains("selected_model")&&!prefs.edit().putString("selected_model",ModelProfiles.BIELIK_SMALL.filename).commit())throw new IOException("QA profile seed");
                try(FileOutputStream file=new FileOutputStream(new File(getFilesDir(),ModelProfiles.BIELIK_SMALL.filename))){file.write("chat".getBytes(StandardCharsets.UTF_8));}
                try(FileOutputStream file=new FileOutputStream(new File(getFilesDir(),ModelProfiles.THREE.filename))){file.write("coder".getBytes(StandardCharsets.UTF_8));}
            }catch(Exception e){throw new RuntimeException(e);}
        }
'''+old)
replace('    private long availableRam(){','''    private boolean qaLight067(){return new File(getFilesDir(),"qa-light-coder067").isFile();}
    private long availableRam(){if(qaLight067())return 5L*1073741824L;''')
replace('''        return CodingProfilePolicy.installed(profile,file.isFile(),file.length());''','''        if(qaLight067()&&profile==ModelProfiles.THREE)return file.isFile()&&file.length()==5;
        return CodingProfilePolicy.installed(profile,file.isFile(),file.length());''')
# Keep actual full-byte hash and identity checks, replace expected size/hash
# solely for the explicitly marked tiny synthetic QA file.
start=s.index('    private void verifyCodingFile(');end=s.index('    private boolean enterCodingModel',start)
section=s[start:end]
section=section.replace('if(!CodingProfilePolicy.installed(profile,target.isFile(),target.length())','long expectedSize=qaLight067()&&profile==ModelProfiles.THREE?5:profile.size;\n        String expectedSha=qaLight067()&&profile==ModelProfiles.THREE?hash("coder"):profile.sha;\n        if(!(target.isFile()&&target.length()==expectedSize)')
section=section.replace('read>profile.size','read>expectedSize').replace('read!=profile.size||target.length()!=profile.size','read!=expectedSize||target.length()!=expectedSize').replace('hex(sum.digest()).equals(profile.sha)','hex(sum.digest()).equals(expectedSha)')
s=s[:start]+section+s[end:]
replace('''            if(!exe.isFile()||!exe.canExecute())throw new IOException("Brak wykonywalnego silnika ARM64.");''','''            if(!qaLight067()&&(!exe.isFile()||!exe.canExecute()))throw new IOException("Brak wykonywalnego silnika ARM64.");''')
replace('''            ProcessBuilder p=new ProcessBuilder(command);''','''            if(qaLight067()){
                if(ModelProfiles.THREE.filename.equals(model.getName())&&(!command.contains("3072")||!command.contains("128")||conversationModelDuringCoding==null))throw new IOException("QA bad light command");
                if(engine!=null&&engine.isAlive())throw new IOException("QA overlapped child");
                android.util.Log.i("BobLightQA","spawn "+model.getName());
            }
            ProcessBuilder p=qaLight067()?new ProcessBuilder("/system/bin/sleep","120"):new ProcessBuilder(command);''')
replace('''        model=previous;conversationModelDuringCoding=null;''','''        model=previous;conversationModelDuringCoding=null;
        if(qaLight067())android.util.Log.i("BobLightQA","restored "+model.getName()+" engine="+(engine==null?"null":engine.isAlive()));''')
old='''    private JSONObject request(String url,JSONObject data,boolean local)throws Exception{'''
if '    private JSONObject requestUncancelled068(String url,JSONObject data,boolean local)throws Exception{' in s:
 old='''    private JSONObject requestUncancelled068(String url,JSONObject data,boolean local)throws Exception{'''
replace(old,old+'''
        if(qaLight067()&&local){
            if(engine==null||!engine.isAlive())throw new IOException("QA child missing");
            if(url.endsWith("/health"))return new JSONObject().put("status","ok");
            if(url.endsWith("/apply-template"))return new JSONObject().put("prompt","QA");
            if(url.endsWith("/tokenize"))return new JSONObject().put("tokens",new JSONArray().put(1));
            if(url.endsWith("/v1/chat/completions")){
                JSONObject message=new JSONObject();
                if(ModelProfiles.THREE.filename.equals(model.getName())){
                    if(conversationModelDuringCoding==null||data==null||!data.toString().contains("example.py"))throw new IOException("QA wrong coding scope");
                    android.util.Log.i("BobLightQA","edit example.py");
                    message.put("content",new JSONObject().put("text","def label(name):\\n    return name.lower()\\n").toString());
                }else{
                    if(!ModelProfiles.BIELIK_SMALL.filename.equals(model.getName()))throw new IOException("QA wrong restored profile");
                    message.put("content","QA gotowa odpowiedź rozmowy.");
                }
                return new JSONObject().put("choices",new JSONArray().put(new JSONObject().put("finish_reason","stop").put("message",message)));
            }
            throw new IOException("QA forbids other local requests");
        }''')
p.write_text(s)
