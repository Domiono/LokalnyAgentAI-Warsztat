package pl.localagent.ai;
import java.util.*;import java.util.regex.*;import java.nio.charset.StandardCharsets;import org.json.*;
/** Exact retained writing version, inert printable HTML; never auto-saves. */
final class DraftPrint069{
 static final String KEY="draft_print069",HOLD="Nie potwierdziłem aktualnej wersji tekstu lub zakresu dokumentu. Najpierw przygotuj tekst w rozmowie. Nie zapisałem ani nie wysłałem żadnego pliku.",READY="Przygotowałem dokument HTML do druku z dokładnej wersji tekstu. Układ jest dostosowany do A4, treść bez zmian. Zapisz dokument poniżej i otwórz go w przeglądarce do wydruku. Niczego jeszcze nie zapisałem w wybranym folderze ani nie wysłałem.";
 static final int LIMIT=48000;
 static final Pattern LEAD=Pattern.compile("^(?:(?:a |to |teraz |prosze )?(?:przygotuj|zrob|utworz|zapisz|daj) (?:mi )?(?:ten tekst|ostatni tekst|z tego (?:tekstu )?dokument|dokument z (?:tego|ostatniego) tekstu|dokument)(?: jako dokument)? (?:do druku|do wydruku|w wersji do druku)|(?:a |to |teraz )?(?:przygotuj|przystosuj) (?:mi )?(?:tekst|go|to) do (?:druku|wydruku))");
 static final Pattern TITLE=Pattern.compile("(?iu)\\s+z tyt(?:uł|ul)em (?:„([^”]{1,120})”|\"([^\"]{1,120})\")\\s*[.!?]?$");
 static final String HEAD="<!doctype html>\n<html lang=\"pl\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'\"><title>";
 static final String STYLE="</title><style>body{font:16px/1.6 system-ui,Arial,sans-serif;color:#17212a;background:#edf2f4;margin:0}main{max-width:760px;margin:32px auto;background:#fff;padding:36px 44px;border:1px solid #cdd8dd}h1{font-size:28px;line-height:1.2;margin:0 0 24px}.draft{white-space:pre-wrap;overflow-wrap:anywhere;tab-size:4;orphans:3;widows:3}@media(max-width:600px){main{margin:0;padding:24px 18px;border:0}}@media print{body{background:#fff;font-size:12pt}main{margin:0;padding:0;max-width:none;border:0}h1{break-after:avoid}}@page{size:A4;margin:18mm}</style></head><body><main>";
 static final class Request{String title;boolean hold;Request(String s,boolean h){title=s;hold=h;}}
 static String norm(String text){return NaturalChat.fold(text).replaceAll("\\s+"," ").trim();}
 static Request request(String text){
  if(text==null||text.length()>400)return null;String raw=text.trim(),fold=norm(raw);if(!LEAD.matcher(fold).find())return null;
  if(PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text))return new Request("",true);
  Matcher title=TITLE.matcher(raw);if(title.find()){String value=title.group(1)==null?title.group(2):title.group(1);return LEAD.matcher(norm(raw.substring(0,title.start()))).matches()&&safeTitle(value)?new Request(value,false):new Request("",true);}
  return new Request("",!LEAD.matcher(fold.replaceFirst("[ .!?]+$","")).matches());
 }
 static boolean safeTitle(String title){if(title==null||title.length()>120||!title.isEmpty()&&(!title.equals(title.trim())||!TextWorkshop065.valid(title)))return false;for(int i=0;i<title.length();i++){char c=title.charAt(i);if(c<32||c==127)return false;}return true;}
 static String escape(String text){return text.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("\"","&quot;").replace("'","&#x27;");}
 static String render(String body,String title)throws Exception{
  if(!TextWorkshop065.valid(body)||!safeTitle(title))throw new IllegalArgumentException(HOLD);
  body=body.replace("\r\n","\n").replace("\r","\n");
  String data=HEAD+escape(title.isEmpty()?"Dokument":title)+STYLE+(title.isEmpty()?"":"<h1>"+escape(title)+"</h1>")+"<article class=\"draft\">"+escape(body)+"</article></main></body></html>\n";
  if(data.getBytes(StandardCharsets.UTF_8).length>LIMIT)throw new IllegalArgumentException(HOLD);return data;
 }
 static boolean authorizedOrigin(JSONArray h,JSONObject a,JSONObject m)throws Exception{
  for(int i=h.length()-1;i>=Math.max(1,h.length()-40);i--){JSONObject row=h.optJSONObject(i);if(row==null||row.optBoolean("context_reset"))break;
   if(!"user".equals(row.optString("role"))||!TextWorkshop065.digest(row.optString("content")).equals(m.optString("request_sha")))continue;
   Request req=request(row.optString("content"));if(req==null||req.hold||!req.title.equals(m.optString("title")))continue;
   JSONObject prev=h.optJSONObject(i-1);if(prev==null||prev.optBoolean("context_reset")||!"assistant".equals(prev.optString("role")))continue;JSONObject pa=prev.optJSONObject("anchor");if(pa==null)continue;
   String kind=pa.optString("kind"),body=prev.optString("content");
   if("writing".equals(kind)&&TextWorkshop065.valid(body)&&TextWorkshop065.digest(body).equals(a.optString("draft_digest065"))&&Objects.equals(TextWorkshop065.version(pa),a.optString("draft_version065",null)))return true;
   if("text_repair065".equals(kind)&&Objects.equals(pa.optString("draft_digest065",null),a.optString("draft_digest065",null))&&Objects.equals(pa.optString("draft_version065",null),a.optString("draft_version065",null)))return true;
  }
  return false;
 }
 static String captured(JSONArray history,JSONObject a){
  try{
   if(a==null||!"text_repair065".equals(a.optString("kind")))return null;
   JSONObject m=a.optJSONObject(KEY);if(m==null||m.length()!=3||!safeTitle(m.optString("title",null))||!authorizedOrigin(history,a,m))return null;
   TextWorkshop065.Draft old=TextWorkshop065.find(history,a.optString("draft_digest065",null),a.optString("draft_version065",null));
   if(old==null)return null;String data=render(old.text,m.getString("title"));return TextWorkshop065.digest(data).equals(m.optString("html_sha"))?data:null;
  }catch(Exception e){return null;}
 }
 static TextWorkshop065.Result prepare(JSONArray history,JSONObject prior,String raw,Request req)throws Exception{
  TextWorkshop065.Draft old=TextWorkshop065.current(history,prior);
  if(req.hold||old==null)return new TextWorkshop065.Result(HOLD,old==null?null:TextWorkshop065.repairAnchor(old));
  String data=render(old.text,req.title);JSONObject a=TextWorkshop065.repairAnchor(old).put(KEY,new JSONObject().put("title",req.title).put("request_sha",TextWorkshop065.digest(raw)).put("html_sha",TextWorkshop065.digest(data)));
  JSONArray withUser=new JSONArray(history.toString());withUser.put(new JSONObject().put("role","user").put("content",raw));
  if(!data.equals(captured(withUser,a)))return new TextWorkshop065.Result(HOLD,TextWorkshop065.repairAnchor(old));
  return new TextWorkshop065.Result(READY,a);
 }
}
