package pl.localagent.ai;
import java.util.*;import java.nio.charset.StandardCharsets;import javax.crypto.Mac;import javax.crypto.spec.SecretKeySpec;import org.json.*;
/** Portable text criteria and exact Tavren fixture, no network. */
public final class TypedResearchUnicodeProbe071 {
 static void check(boolean yes){if(!yes)throw new AssertionError();}
 static String repeat(String s,int n){StringBuilder b=new StringBuilder();for(int i=0;i<n;i++)b.append(s);return b.toString();}
 public static void main(String[] args)throws Exception{
  TypedResearch071.Criterion c=new TypedResearch071.Criterion("v","value","Pole: ",".","");
  String[] values={"2.4.0","Łódź ²Ⅳ_","A + B (C)-D","_abc","𐐀","A"+repeat("0",119),"𐐀"+repeat("a",119),"", " A","A ",".A","A.","A\u0301","A\u203fB","A🙂","A/B","A, B","A\tB","A"+repeat("0",120),"𐐀"+repeat("a",120)};
  for(int i=0;i<values.length;i++){TypedResearch071.Value v=TypedResearch071.observation("Pole: "+values[i]+".",c);check((v!=null)==(i<7));if(v!=null){check(v.display.equals(values[i]));check(v.start==6&&v.end==6+values[i].codePointCount(0,values[i].length()));}}
  byte[] key=new byte[32];Arrays.fill(key,(byte)'k');Portable070.MacProvider signer=data->{Mac m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(key,"HmacSHA256"));return m.doFinal(data);};
  String question="Jakie sa wymagania Tavren dotyczace pamieci i wersji?",query="wymagania tavren dotyczace pamieci i wersji";List<TypedResearch071.Criterion> criteria=Arrays.asList(new TypedResearch071.Criterion("pole1","number","Tavren pamiec: ",".","MiB"),new TypedResearch071.Criterion("pole2","value","Tavren wersja: ",".",""),new TypedResearch071.Criterion("pole3","value","Tavren GPU: ",".",""));
  NativeBrowserReview070 owner=new NativeBrowserReview070(true,signer,s->true,()->1000L);List<String> trace=new ArrayList<>();
  JSONObject p=owner.prepareTyped071(question,criteria,true);
  TypedResearch071.Searcher search=q->{check(query.equals(q));trace.add("SEARCH "+q);StringBuilder html=new StringBuilder();for(int i=1;i<=5;i++){String url="https://tavren-"+i+".example.org/docs";html.append("<a class='result__a' href='").append(url).append("'>Dokumentacja ").append(i).append("</a><a class='result__snippet' href='").append(url).append("'>777 MiB fake snippet</a>");}JSONArray rows=new JSONArray();for(String[] row:PublicHtmlSearch.parse(html.toString()))rows.put(new JSONObject().put("url",row[0]).put("label",row[1]).put("snippet",row[2]));return new JSONObject().put("query",q).put("links",rows).put("provider",TypedResearch071.PROVIDER);};
  TypedResearch071.Reader reader=(url,capture)->{trace.add("GET "+url);String html=url.contains("tavren-4.")?"<main><p>Tavren pamiec: 64 MiB.</p><p hidden>Tavren pamiec: 900 MiB.</p></main>":url.contains("tavren-5.")?"<main><p>Tavren wersja: 2.4.0.</p></main>":"<main><p>Wymagania Tavren dotyczace pamieci i wersji omawiane sa ogolnie bez podanych konkretnych wartosci.</p></main>";byte[] raw=html.getBytes(StandardCharsets.UTF_8);PublicWeb.Page page=PublicWeb.extractDocument(url,raw,"text/html");capture.accept(url,raw,"text/html",page);return page;};
  check(trace.isEmpty());JSONObject x=owner.executeTyped071(p.getString("token"),p.getString("plan_sha"),true,search,reader);JSONObject b=x.getJSONObject("body");JSONArray v=b.getJSONArray("criteria");check(v.length()==3);
  check(v.getJSONObject(0).getJSONArray("evidence").getJSONObject(0).getString("value").equals("64 MiB"));check(v.getJSONObject(1).getJSONArray("evidence").getJSONObject(0).getString("value").equals("2.4.0"));check(v.getJSONObject(2).getString("state").equals("unknown"));check(!b.getBoolean("truth_verified"));
  List<String> expected=new ArrayList<>();expected.add("SEARCH "+query);for(int i=1;i<=5;i++)expected.add("GET https://tavren-"+i+".example.org/docs");check(trace.equals(expected));check(GoalContract068.canonical(x).equals(GoalContract068.canonical(owner.lastTyped071())));check(trace.equals(expected));
  System.out.println("PASS typed text Unicode 20 vectors, exact Tavren memory64 and version2.4.0, GPU unknown, five source GETs, no repeat; current signed owner receipt");
 }
}
