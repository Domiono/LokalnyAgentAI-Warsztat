"""CI-only fixture. Alters disposable emulator sources, never release source."""
from pathlib import Path
import json
p=Path("src/pl/localagent/ai/MainActivity.java");s=p.read_text()
def repl(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
source="""extends RefCounted

func step_speed(speed: float, throttle: float, delta: float) -> float:
    if throttle != 0.0:
        speed = clampf(speed + throttle * 5.0 * delta, -20.0, 20.0)
    else:
        speed = speed # bug, stays same
    return speed
"""
quote=lambda x:json.dumps(x,ensure_ascii=True)
repl("public class MainActivity extends Activity {", "public class MainActivity extends Activity {\n    private String qaCase,qaRunning;private int qaGuardRequests;\n    private static final String QA_SOURCE="+quote(source)+";")
line='if(stored!=null)try{tree=Uri.parse(stored);if(!projectGrantValid()){tree=null;previousProjectUnavailable=true;}}catch(Exception ignored){tree=null;previousProjectUnavailable=true;}'
repl(line,line+'''
        qaCase=getIntent().getStringExtra("qa_case");
        if(qaCase!=null){
            model=new File(getFilesDir(),ModelProfiles.BIELIK_SMALL.filename);
            prefs.edit().putString("selected_model",model.getName()).apply();
            tree="no-project".equals(qaCase)?null:Uri.parse("content://qa.synthetic/tree/demo");
            try{
                if(qaCase.startsWith("offline")){model.delete();if(qaCase.equals("offline-wrap-save")&&!new File(getFilesDir(),"qa-clock.txt").exists())java.nio.file.Files.write(new File(getFilesDir(),"qa-clock.txt").toPath(),"extends RefCounted\\n\\nfunc step_clock(hour: float, delta: float, rate: float) -> float:\\n    return hour + delta * rate\\n".getBytes(StandardCharsets.UTF_8));}else new FileOutputStream(model).close();
                File q=new File(getFilesDir(),ModelProfiles.SEVEN.filename);
                if("missing".equals(qaCase)||qaCase.startsWith("offline")){q.delete();}
                else if("coder-four".equals(qaCase)){q.delete();File small=new File(getFilesDir(),ModelProfiles.CODE_FOUR.filename);try(RandomAccessFile r=new RandomAccessFile(small,"rw")){r.setLength(ModelProfiles.CODE_FOUR.size);}}
                else try(RandomAccessFile r=new RandomAccessFile(q,"rw")){r.setLength(ModelProfiles.SEVEN.size);}
            }catch(IOException e){throw new RuntimeException(e);}
        }
''')
repl('private boolean projectGrantValid(){','private boolean projectGrantValid(){if(qaCase!=null)return !qaCase.endsWith("-revoked");')
repl('private boolean textRunning(){java.lang.Process p=engine;', 'private boolean textRunning(){if(qaCase!=null)return qaRunning!=null&&qaRunning.equals(model.getName());java.lang.Process p=engine;')
repl('private void stopEngine(){engineReady=false;', 'private void stopEngine(){qaRunning=null;engineReady=false;')
repl('private void stopEngineAndWait()throws InterruptedException,IOException{','private void stopEngineAndWait()throws InterruptedException,IOException{if(qaCase!=null){qaRunning=null;return;}')
repl('private void verifyCodingFile(File target,ModelProfiles profile)throws Exception{','private void verifyCodingFile(File target,ModelProfiles profile)throws Exception{if(qaCase!=null)return;')
repl('private long availableRam(){','private long availableRam(){if(qaCase!=null)return ("low".equals(qaCase)||qaCase.endsWith("-low"))?(long)(4.5*1073741824L):"coder-four".equals(qaCase)?(long)(6.4*1073741824L):10L*1073741824L;')
repl('private void ensureEngine()throws Exception{','''private void ensureEngine()throws Exception{
        if(qaCase!=null){
            if(qaCase.startsWith("offline"))throw new IOException("QA offline fixture: inference must not run");
            qaRunning=model.getName();
            if("engine-error".equals(qaCase)&&qaRunning.equals(ModelProfiles.SEVEN.filename))throw new IOException("QA synthetic engine failure");
            showChatStatus(conversationModelDuringCoding!=null?"Profil programistyczny gotowy.":"Rozmowa gotowa. Napisz wiadomość.");return;
        }''')
repl('private FileListing fileListing(String directory)throws Exception{','''private FileListing fileListing(String directory)throws Exception{
        if(qaCase!=null){FileListing f=new FileListing();f.paths.put(qaCase.startsWith("offline-wrap")?"weather_clock.gd":"vehicle_controller.gd");return f;}''')
repl('private byte[] rawFile(String path)throws Exception{','''private byte[] rawFile(String path)throws Exception{
        if(qaCase!=null){if("offline-wrap-save".equals(qaCase)){if(!"weather_clock.gd".equals(path))throw new IOException("QA invalid clock fixture path");return java.nio.file.Files.readAllBytes(new File(getFilesDir(),"qa-clock.txt").toPath());}if("offline-wrap".equals(qaCase)){if(!"weather_clock.gd".equals(path))throw new IOException("QA invalid clock fixture path");return ("extends RefCounted\\n\\nfunc step_clock(hour: float, delta: float, rate: float) -> float:\\n    return hour + delta * rate\\n").getBytes(StandardCharsets.UTF_8);}if(!"vehicle_controller.gd".equals(path))throw new IOException("QA invalid fixture path");return QA_SOURCE.getBytes(StandardCharsets.UTF_8);}''')
repl('private JSONObject request(String url,JSONObject data,boolean local)throws Exception{','''private JSONObject request(String url,JSONObject data,boolean local)throws Exception{
        if(qaCase!=null){
            if(!local||data==null||!url.endsWith("/v1/chat/completions"))throw new IOException("QA prohibits network");
            JSONObject format=data.optJSONObject("response_format");String value;
            if(format==null){
                if(!ModelProfiles.BIELIK_SMALL.filename.equals(model.getName())||!model.getName().equals(qaRunning))throw new IOException("QA wrong conversation model");
                value="QA-ROZMOWA: Bielik dziala.";
            }else{
                if(!("coder-four".equals(qaCase)?ModelProfiles.CODE_FOUR.filename:ModelProfiles.SEVEN.filename).equals(model.getName())||!model.getName().equals(qaRunning))throw new IOException("QA wrong coding model");
                JSONObject properties=format.getJSONObject("schema").getJSONObject("properties"),out=new JSONObject();
                if(properties.has("path"))out.put("path","vehicle_controller.gd").put("reason","QA synthetic");
                else if(properties.has("action"))out.put("action","repair").put("line",7).put("cause","Brak hamowania po zwolnieniu gazu.").put("fix","Zbliz speed do zera.");
                else if(properties.has("text"))out.put("text",QA_SOURCE.replace("speed = speed # bug, stays same","speed = move_toward(speed, 0.0, 5.0 * delta)"));
                else throw new IOException("QA unexpected schema");
                value=out.toString();
            }
            return new JSONObject().put("choices",new JSONArray().put(new JSONObject().put("message",new JSONObject().put("content",value))));
        }''')
repl('private Uri resolve(String rel)throws Exception{','private Uri resolve(String rel)throws Exception{if("offline-wrap-save".equals(qaCase)&&"weather_clock.gd".equals(rel))return Uri.parse("content://qa.synthetic/tree/demo/document/clock");')
repl('()->getContentResolver().openOutputStream(target,"wt"),()->rawFile(p.path)','()->"offline-wrap-save".equals(qaCase)?new FileOutputStream(new File(getFilesDir(),"qa-clock.txt")):getContentResolver().openOutputStream(target,"wt"),()->rawFile(p.path)')
p.write_text(s)

# Test-only replacement for undo provider writes. Keep the release source untouched.
s=p.read_text()
needle='return getContentResolver().openOutputStream(target,"wt");'
assert s.count(needle)==1
s=s.replace(needle,'return "offline-wrap-save".equals(qaCase)?new FileOutputStream(new File(getFilesDir(),"qa-clock.txt")):getContentResolver().openOutputStream(target,"wt");')
p.write_text(s)
manifest=Path("AndroidManifest.xml")
s=manifest.read_text()
assert 'android:allowBackup="false"' in s
manifest.write_text(s.replace('android:allowBackup="false"','android:allowBackup="false" android:debuggable="true"'))

# New feature fixtures: direct named-file model retry, stale source, offline zero.
s=p.read_text()
needle='if(qaCase!=null){\n            model=new File'
assert s.count(needle)==1
# Write only test data, keep it across an app-process restart.
s=s.replace('if(qaCase!=null){\n            model=new File','if(qaCase!=null){\n            model=new File',1)
needle='File q=new File(getFilesDir(),ModelProfiles.SEVEN.filename);'
assert s.count(needle)==1
s=s.replace(needle, """if(qaCase.startsWith("coder-direct")&&!new File(getFilesDir(),"qa-angle.txt").exists())java.nio.file.Files.write(new File(getFilesDir(),"qa-angle.txt").toPath(),"extends RefCounted\\nfunc turn_angle(angle: float, change: float) -> float:\\n    return angle + change\\n".getBytes(StandardCharsets.UTF_8));
                File q=new File(getFilesDir(),ModelProfiles.SEVEN.filename);""")
needle='f.paths.put(qaCase.startsWith("offline-wrap")?"weather_clock.gd":"vehicle_controller.gd")'
assert s.count(needle)==1
s=s.replace(needle,'f.paths.put(qaCase.startsWith("offline-wrap")?"weather_clock.gd":qaCase.startsWith("coder-direct")?"angle.gd":qaCase.equals("offline-zero")?"ratio.gd":"vehicle_controller.gd")')
needle='if(qaCase!=null){if("offline-wrap-save".equals(qaCase))'
assert s.count(needle)==1
s=s.replace(needle,'''if(qaCase!=null){if(qaCase.startsWith("coder-direct")){if(!"angle.gd".equals(path))throw new IOException("QA invalid angle path");return java.nio.file.Files.readAllBytes(new File(getFilesDir(),"qa-angle.txt").toPath());}if("offline-zero".equals(qaCase)){if(!"ratio.gd".equals(path))throw new IOException("QA invalid ratio path");return "extends RefCounted\\nfunc ratio(n: float, d: float) -> float:\\n    return n / d\\n".getBytes(StandardCharsets.UTF_8);}if("offline-wrap-save".equals(qaCase))''')
needle='else if(properties.has("text"))out.put("text",QA_SOURCE.replace'
assert s.count(needle)==1
s=s.replace(needle,'''else if(properties.has("text")&&qaCase.startsWith("coder-direct")){
                    String source="extends RefCounted\\nfunc turn_angle(angle: float, change: float) -> float:\\n    return angle + change\\n";
                    if(qaCase.endsWith("-stale")&&qaGuardRequests==0)java.nio.file.Files.write(new File(getFilesDir(),"qa-angle.txt").toPath(),(source+"# external edit\\n").getBytes(StandardCharsets.UTF_8));
                    out.put("text",source.replace("angle + change",qaGuardRequests++==0?"(angle + change) % 360":"fposmod(angle + change, 360.0)"));
                }
                else if(properties.has("text"))out.put("text",QA_SOURCE.replace''')
needle='private Uri resolve(String rel)throws Exception{'
assert s.count(needle)==1
s=s.replace(needle,needle+'if(qaCase!=null&&qaCase.startsWith("coder-direct")&&"angle.gd".equals(rel))return Uri.parse("content://qa.synthetic/tree/demo/document/angle");if("offline-zero".equals(qaCase)&&"ratio.gd".equals(rel))return Uri.parse("content://qa.synthetic/tree/demo/document/ratio");')
p.write_text(s)
# QA fixture only: malformed JSON for model-free actual chat syntax check.
s=p.read_text()
needle='if(qaCase!=null){if(qaCase.startsWith("coder-direct"))'
assert s.count(needle)==1
s=s.replace(needle,'''if(qaCase!=null){if("offline-syntax".equals(qaCase)){if(!"settings.json".equals(path))throw new IOException("QA invalid JSON path");return "{\\"a\\":1} trailing".getBytes(StandardCharsets.UTF_8);}if(qaCase.startsWith("coder-direct"))''')
p.write_text(s)

# Fifth batch feature: exact typed interpolation fixture, no network or writes.
s=p.read_text()
needle='if(qaCase!=null){if("offline-syntax".equals(qaCase))'
assert s.count(needle)==1
s=s.replace(needle,'if(qaCase!=null){if("offline-blend".equals(qaCase)){if(!"vehicle_controller.gd".equals(path))throw new IOException("QA invalid blend path");return "extends RefCounted\\nfunc step_blend(a: float,b: float,w: float) -> float:\\n    return a + b * w\\n".getBytes(StandardCharsets.UTF_8);}if("offline-syntax".equals(qaCase))')
p.write_text(s)
# QA only: a sparse fixture for a stored model with expected file size, not actual weights.
s=p.read_text()
needle='File q=new File(getFilesDir(),ModelProfiles.SEVEN.filename);'
assert s.count(needle)==1
s=s.replace(needle,'''if("readiness-low".equals(qaCase)){try(RandomAccessFile r=new RandomAccessFile(model,"rw")){r.setLength(ModelProfiles.BIELIK_SMALL.size);}}
                '''+needle)
s=s.replace('return ("low".equals(qaCase)||qaCase.endsWith("-low"))?','return "readiness-low".equals(qaCase)?5_000_000_000L:("low".equals(qaCase)||qaCase.endsWith("-low"))?')
p.write_text(s)
# QA only: three text files with exact same/different line endings, malformed JSON, simple Godot.
s=p.read_text()
needle='if(qaCase!=null){FileListing f=new FileListing();'
assert s.count(needle)==1
s=s.replace(needle,'''if("offline-audit".equals(qaCase)){FileListing f=new FileListing();for(String p:new String[]{"a.py","b.py","c.py","broken.json","tree.gd"})f.paths.put(p);return f;}'''+needle)
needle='if(qaCase!=null){if("offline-blend".equals(qaCase))'
assert s.count(needle)==1
s=s.replace(needle,'''if("offline-audit".equals(qaCase)){
 if("a.py".equals(path)||"b.py".equals(path))return "def a():\\r\\n    return 1\\r\\n".getBytes(StandardCharsets.UTF_8);
 if("c.py".equals(path))return "def a():\\n    return 1\\n".getBytes(StandardCharsets.UTF_8);
 if("broken.json".equals(path))return "{\\"x\\":1} trailing".getBytes(StandardCharsets.UTF_8);
 if("tree.gd".equals(path))return "extends RefCounted\\n".getBytes(StandardCharsets.UTF_8);
 throw new IOException("QA forbidden source");
}'''+needle)
p.write_text(s)
# QA only: actual small local bytes, pinned test hash in fixture; production expected hashes unchanged.
s=p.read_text()
needle='if("readiness-low".equals(qaCase)){try(RandomAccessFile r=new RandomAccessFile(model,"rw")){r.setLength(ModelProfiles.BIELIK_SMALL.size);}}'
assert s.count(needle)==1
s=s.replace(needle,needle+'''if("integrity-valid".equals(qaCase)||"integrity-bad".equals(qaCase)){try(FileOutputStream out=new FileOutputStream(model)){out.write(("integrity-valid".equals(qaCase)?"fixture model bytes":"xixture model bytes").getBytes(StandardCharsets.UTF_8));}}''')
needle='ModelIntegrity052.check(selected,profile.size,profile.sha)'
assert s.count(needle)==1
import hashlib
s=s.replace(needle,'ModelIntegrity052.check(selected,qaCase!=null&&qaCase.startsWith("integrity-")?19L:profile.size,qaCase!=null&&qaCase.startsWith("integrity-")?"'+hashlib.sha256(b'fixture model bytes').hexdigest()+'":profile.sha)')
needle='if("offline-audit".equals(qaCase)){FileListing f=new FileListing();'
assert s.count(needle)==1
s=s.replace(needle,'''if("offline-diagnostics".equals(qaCase)){FileListing f=new FileListing();for(String p:new String[]{"settings.json","calc.py","crash.txt"})f.paths.put(p);return f;}'''+needle)
needle='if("offline-audit".equals(qaCase)){\n if("a.py".equals(path)'
assert s.count(needle)==1
s=s.replace(needle,'''if("offline-diagnostics".equals(qaCase)){
 if("settings.json".equals(path))return "{\\"x\\":1,\\"x\\":2}".getBytes(StandardCharsets.UTF_8);
 if("calc.py".equals(path))return "def f():\\n    return 3/0\\n".getBytes(StandardCharsets.UTF_8);
 if("crash.txt".equals(path))return "Traceback (most recent call last):\\n File \\"/tmp/test/calc.py\\", line 2\\n".getBytes(StandardCharsets.UTF_8);
 throw new IOException("QA forbidden source");
}'''+needle)
p.write_text(s)
s=p.read_text()
needle='if("offline-diagnostics".equals(qaCase)){FileListing f=new FileListing();'
assert s.count(needle)==1
s=s.replace(needle,'''if("offline-sampletools".equals(qaCase)){FileListing f=new FileListing();f.paths.put("price.py");return f;}'''+needle)
needle='if("offline-diagnostics".equals(qaCase)){\n if("settings.json".equals(path)'
assert s.count(needle)==1
s=s.replace(needle,'''if("offline-sampletools".equals(qaCase)){if("price.py".equals(path))return "def total(price, discount):\\n    return price * (1-discount)\\n".getBytes(StandardCharsets.UTF_8);throw new IOException("QA forbidden source");}'''+needle)
needle='private Uri resolve(String rel)throws Exception{'
assert s.count(needle)==1
s=s.replace(needle,needle+'''if("offline-sampletools".equals(qaCase)){if("calc.html".equals(rel)||"length.html".equals(rel))return null;if("existing.html".equals(rel))return Uri.parse("content://qa.synthetic/tree/demo/document/existing.html");}''')
p.write_text(s)

# New feature fixture. All references are synthetic and no actual project is accessed.
s=p.read_text()
needle='if("offline-sampletools".equals(qaCase)){FileListing f=new FileListing();'
assert s.count(needle)==1
s=s.replace(needle,'if("offline-scriptassets".equals(qaCase)){FileListing f=new FileListing();f.paths.put("main.gd");return f;}'+needle)
needle='if("offline-sampletools".equals(qaCase)){if("price.py".equals(path))'
assert s.count(needle)==1
s=s.replace(needle,'if("offline-scriptassets".equals(qaCase)){if(!"main.gd".equals(path))throw new IOException("QA missing script");return '+quote('extends "res://missing.gd"\nconst ICON = preload("res://icon.png")\nvar missing = load("res://missing.tscn")\nvar dynamic = load(path)\n# var ignored = preload("res://ignore.png")\nconst BAD = preload("res://../token.txt")\nconst UID = preload("uid://abc")\n'.replace('\\n','\n'))+'.getBytes(StandardCharsets.UTF_8);}'+needle)
needle='private boolean projectAssetExists(String path)throws Exception{'
assert s.count(needle)==1
s=s.replace(needle,needle+'if("offline-scriptassets".equals(qaCase)){if(path.contains(".."))throw new IOException("QA excluded");return path.equals("project.godot")||path.equals("icon.png");}')
p.write_text(s)
