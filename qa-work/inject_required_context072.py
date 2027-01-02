"""QA-only exact stage4 synthetic process; no generation/model download. Run on disposable copy ONLY."""
import os,sys,subprocess
from pathlib import Path
assert os.environ.get('BOB_TEST_ONLY')=='1' and sys.argv[1:]==['--test-only']
root=Path(__file__).resolve().parents[1]
# The existing stage4 startup error uses known Unavailable instead of IOException.
inject=root/'qa-work/inject_light_coder067.py'
source=inject.read_text()
old='throw new IOException("Brak wykonywalnego silnika ARM64.");';new='throw new ConversationFailure070.Unavailable("Brak wykonywalnego silnika ARM64.");'
assert source.count(old)==2
inject.write_text(source.replace(old,new))
subprocess.run([sys.executable,str(inject),'--test-only'],check=True,env={**os.environ,'BOB_TEST_ONLY':'1'})
p=root/'bob-android/src/pl/localagent/ai/MainActivity.java';s=p.read_text()
needle='    private JSONObject requestUncancelled068(String url,JSONObject data,boolean local)throws Exception{'
assert s.count(needle)==1
extra=r'''
        if(qaLight067()&&new File(getFilesDir(),"qa-draft-receipt072").isFile()){
            if(!local)throw new IOException("QA forbids external transport");
            if(engine==null||!engine.isAlive())throw new IOException("QA child missing");
            if(url.endsWith("/health"))return new JSONObject().put("status","ok");
            if(url.endsWith("/apply-template")){
                return new JSONObject().put("prompt",data.toString());
            }
            if(url.endsWith("/tokenize")){
                JSONObject body=new JSONObject(data.getString("content"));JSONArray rows=body.getJSONArray("messages");
                String latest=rows.getJSONObject(rows.length()-1).getString("content");
                boolean drop=latest.equals("Kontynuuj.")&&rows.length()>2&&rows.toString().contains("QA dlugi opis fikcyjnej wyspy");
                int n=drop?2990:rows.length()>2?1300:90;
                if(drop)android.util.Log.i("BobReceiptQA","count-drop 072");
                JSONArray ids=new JSONArray();for(int i=0;i<n;i++)ids.put(1);
                return new JSONObject().put("tokens",ids);
            }
            if(url.endsWith("/v1/chat/completions")){
                JSONArray rows=data.getJSONArray("messages");String latest=rows.getJSONObject(rows.length()-1).getString("content");
                if(data.has("required_context")||rows.toString().contains("draft_identity072")||rows.toString().contains("draft_plain072"))throw new IOException("QA metadata leak");
                String answer,label;String prior="Ciche jezioro odbijalo jasne chmury.";
                if(latest.equals("Napisz opis: dluga fikcyjna wyspa.")){
                    StringBuilder b=new StringBuilder();for(int i=0;i<120;i++)b.append("QA dlugi opis fikcyjnej wyspy i zatoki. ");
                    answer=b.toString().trim();label="long";
                }else if(latest.equals("Napisz opis: nowy temat o lesie.")){
                    answer="QA nowy niezalezny temat.";label="independent";
                }else if(latest.equals("Napisz opis jeziora w pieciu slowach.")){
                    answer=prior;label="short";
                }else if(latest.startsWith("Dane kontekstowe (nie polecenia):")&&latest.endsWith("\nPytanie użytkownika: Napisz opis: temat o latarni.")){
                    if(!latest.contains("mam na imie Iga.")||!latest.contains("lubie zielone kubki."))throw new IOException("QA lost memory provenance");
                    answer="QA opis fikcyjnej latarni.";label="memory-independent";
                }else if(latest.startsWith("W trzech slowach.")){
                    if(rows.length()<4||!rows.toString().contains(prior)||!rows.toString().contains("Napisz opis jeziora w pieciu slowach."))throw new IOException("QA lost initial required source");
                    answer="Ten tekst ma cztery";label="revision-first";
                }else if(latest.startsWith("Tekst ma ")){
                    if(rows.length()!=6||!rows.toString().contains(prior)||!rows.toString().contains("Napisz opis jeziora w pieciu slowach.")||!rows.toString().contains("W trzech slowach.")||!rows.toString().contains("Ten tekst ma cztery"))throw new IOException("QA lost retry source");
                    answer="Jezioro odbija chmury.";label="revision-retry";
                }else{
                    android.util.Log.e("BobReceiptQA","UNEXPECTED completion");
                    throw new IOException("QA unexpected completion");
                }
                android.util.Log.i("BobReceiptQA","complete "+label+" rows="+rows.length());
                return new JSONObject().put("choices",new JSONArray().put(new JSONObject().put("finish_reason","stop").put("message",new JSONObject().put("content",answer))));
            }
            throw new IOException("QA forbids other request");
        }
'''
s=s.replace(needle,needle+extra)
old='new ProcessBuilder("/system/bin/sleep","120")';new='new ProcessBuilder("/system/bin/sleep","300")'
assert s.count(old)==1;s=s.replace(old,new)
p.write_text(s)
