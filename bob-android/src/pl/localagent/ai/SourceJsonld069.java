package pl.localagent.ai;
import java.util.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
import org.jsoup.nodes.*;
/** Inert bounded Schema.org article declarations tied to exact read URL. */
final class SourceJsonld069 {
 static final int CAP=32768,MAX_SCRIPTS=8;
 static final Set<String> TYPES=new HashSet<>(Arrays.asList("Article","NewsArticle","BlogPosting","TechArticle"));
 static final Set<String> CONTEXT=new HashSet<>(Arrays.asList("https://schema.org","https://schema.org/","http://schema.org","http://schema.org/"));
 static String string(Map<String,JsonValues057.Rec> records,String path){
  JsonValues057.Rec r=records.get(path);return r!=null&&"string".equals(r.type)?(String)r.value:null;
 }
 static boolean type(Map<String,JsonValues057.Rec> records,String path,String kind){
  JsonValues057.Rec r=records.get(path);return r!=null&&kind.equals(r.type);
 }
 static void collect(JSONObject dates,String text,String url){
  if(text==null||text.length()>CAP||text.getBytes(StandardCharsets.UTF_8).length>CAP)return;
  String key=PublicResearch.resourceKey(url);if(key==null)return;
  final Map<String,JsonValues057.Rec> records;
  try{records=JsonValues057.records(text);}catch(Exception|StackOverflowError invalid){return;}
  if(!type(records,"","object")||!CONTEXT.contains(string(records,"/@context")))return;
  List<String> prefixes=new ArrayList<>();prefixes.add("");
  if(type(records,"/@graph","array"))for(int i=0;i<32;i++)prefixes.add("/@graph/"+i);
  for(String p:prefixes){
   if(!type(records,p,"object")||(!p.isEmpty()&&records.containsKey(p+"/@context"))||!TYPES.contains(string(records,p+"/@type")))continue;
   List<String> refs=new ArrayList<>();
   for(String field:new String[]{"/url","/mainEntityOfPage"}){
    String loc=p+field;if(!records.containsKey(loc))continue;String value=string(records,loc);
    if(field.equals("/mainEntityOfPage")&&type(records,loc,"object"))value=records.containsKey(loc+"/@context")?null:string(records,loc+"/@id");
    refs.add(value);
   }
   if(refs.isEmpty())continue;boolean same=true;for(String ref:refs)if(!key.equals(PublicResearch.resourceKey(ref)))same=false;if(!same)continue;
   for(String[] pair:new String[][]{{"datePublished","published"},{"dateModified","updated"}}){
    String loc=p+"/"+pair[0];if(!records.containsKey(loc))continue;
    try{
     JSONObject item=dates.optJSONObject(pair[1]);if(item==null){item=new JSONObject().put("days",new JSONArray()).put("invalid",false);dates.put(pair[1],item);}
     JSONArray days=item.getJSONArray("days");String d=SourceDates065.day(string(records,loc));boolean duplicate=false;
     for(int i=0;i<days.length();i++)duplicate|=days.optString(i).equals(d);
     if(d==null||days.length()>=4&&!duplicate)item.put("invalid",true);else if(!duplicate)days.put(d);
     item.put("jsonld069",true);
    }catch(JSONException invalid){return;}
   }
  }
 }
 static void capture(JSONObject dates,Document doc,String url,Runnable checkpoint){
  int count=0;
  for(Element e:doc.select("head > script")){
   if(!"application/ld+json".equalsIgnoreCase(e.attr("type").trim())||e.hasAttr("src"))continue;
   boolean hidden=false;for(Element p=e;p!=null;p=p.parent())if(VisibleEvidence.hiddenSelf(p))hidden=true;
   if(hidden)continue;if(++count>MAX_SCRIPTS)break;checkpoint.run();
   collect(dates,e.data(),url);
  }
 }
}
