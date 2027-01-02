package pl.localagent.ai;
import java.nio.file.*;import java.util.*;import org.json.*;
public final class CertaintyNativeProbe074{
 static void req(boolean x,String m){if(!x)throw new AssertionError(m);}
 static List<String> key(List<ResearchBasis069.Item> a){List<String> r=new ArrayList<>();for(ResearchBasis069.Item x:a)r.add(x.source+"|"+x.row.optString("url")+"|"+x.quote);return r;}
 public static void main(String[] args)throws Exception{
  JSONArray fixtures=new JSONArray(Files.readString(Paths.get(args[0])));int count=0;
  for(int n=0;n<fixtures.length();n++){
   JSONObject c=fixtures.getJSONObject(n);String q=c.getString("query"),goal="Przeszukaj internet o "+q;
   req(q.equals(ResearchPolicy.explicitReadQuery(goal)),"exact native ingress");
   ResearchStop059 stop=new ResearchStop059();GoalPublicResearch068.Result first=stop.execute(()->GoalPublicResearch068.run(goal,q,"explicit",null,m->{},(u,t,b)->{}));req(stop.finish(),"actual public research completed");
   JSONObject a=first.evidence;JSONArray sources=c.getJSONArray("sources"),urls=a.getJSONArray("sources");req(sources.length()==urls.length()&&"verified".equals(a.getJSONObject("goal_public068").getJSONObject("last_step").getString("status")),"source receipt");
   List<String> want=new ArrayList<>();
   for(int i=0;i<sources.length();i++){JSONObject x=sources.getJSONObject(i);String u=x.getString("url"),v=x.getString("quote");req(u.equals(urls.getString(i))&&first.text.contains(v),"actual initial quote");want.add((i+1)+"|"+u+"|"+v);}
   req(key(ResearchBasis069.visible(a,first.text)).equals(want),"exact initial displayed source binding "+first.text);
   req(!a.toString().contains("DECOY-775"),"hidden decoy");
   String previous=first.text;if(!c.isNull("before")){previous=SourceDates065.answer(a,0);req(key(ResearchBasis069.visible(a,previous)).isEmpty(),"metadata-only quote");want.clear();}
   try(TurnCeiling071.Scope local=TurnCeiling071.enter(TurnCeiling071.Mode.LOCAL_ONLY)){
    ResearchTrace068.Result one=ResearchTrace068.run(a,previous,ResearchTrace068.request(c.getString("certainty"),a));
    req(key(ResearchBasis069.visible(one.evidence,one.text)).equals(want),"certainty exact source binding");
    ResearchTrace068.Result two=ResearchTrace068.run(one.evidence,one.text,ResearchTrace068.request(c.getString("basis"),one.evidence));
    req(key(ResearchBasis069.visible(two.evidence,two.text)).equals(want),"basis exact source binding");
    req(two.text.contains(want.isEmpty()?ResearchBasis069.HOLD:ResearchBasis069.BASE)&&GoalContract068.canonical(two.evidence).equals(GoalContract068.canonical(a)),"actual current receipt unchanged");
    req(ResearchTrace068.request(c.getString("basis"),null)==null&&ResearchTrace068.request(c.getString("basis"),new JSONObject().put("kind","local_chat_history"))==null,"no old owner");
    try{PublicWeb.readPage(sources.getJSONObject(0).getString("url"));throw new AssertionError("local read escaped");}catch(TurnCeiling071.Blocked expected){}
   }
   count+=want.size();System.out.println("PASS JVM actual source and certainty "+c.getString("id")+" exact bindings "+want.size());
  }
  req(count==5,"total source bindings");System.out.println("PASS JVM actual strict lower transport, five exact source bindings, metadata HOLD, local cutoff; no Android UI claim.");
 }
}
