package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Natural comparison of two public bare domains using actual scoped page reads. */
final class SiteCompare067{
 static final String HOLD="Podaj dwie różne publiczne domeny i wspólne kryterium, np. „Porównaj cennik wynajmu na example.com i example.org”.";
 static final String D="[a-z0-9.-]+";
 static final Pattern FIRST=Pattern.compile("(?:porownaj|zestaw|czym roznia sie)\\s+(.+?)\\s+na\\s+(?:stronie\\s+)?("+D+")\\s+(?:i|oraz|z)\\s+(?:stronie\\s+)?("+D+")");
 static final Pattern SECOND=Pattern.compile("(?:porownaj|zestaw|czym roznia sie)\\s+("+D+")\\s+(?:i|oraz|z)\\s+("+D+")\\s+(?:pod katem|pod wzgledem|w sprawie|wedlug)\\s+(.+)");
 static final Pattern PRIVATE=Pattern.compile("\\b(?:moj\\w*|twoj\\w*|nasz\\w*|mnie|mam|konto\\w*|logow\\w*|hasl\\w*|prywatn\\w*|adres\\w*|pesel\\w*|token\\w*|dane|projekt\\w*|plik\\w*)\\b");
 static String[] request(String text){
  if(text==null||text.length()>220)return null;
  String t=ResearchPolicy.fold(text).replaceFirst("[ .!?]+$",""),u,v,q;Matcher m=FIRST.matcher(t);
  if(m.matches()){q=m.group(1);u=m.group(2);v=m.group(3);}else{m=SECOND.matcher(t);if(!m.matches())return null;u=m.group(1);v=m.group(2);q=m.group(3);}
  if(!PublicWeb.validHost(u)||!PublicWeb.validHost(v))return null;
  if(PublicWeb.domains(text).size()!=2||u.replaceFirst("^www\\.","").equals(v.replaceFirst("^www\\.",""))||PRIVATE.matcher(q).find())return new String[0];
  q=ResearchRefine061.safe(q);if(q==null||!q.matches("[a-z0-9 .()+_-]+")||PageEvidence.localKeys(q).isEmpty()||PageEvidence.localKeys(q).size()>PageEvidence.MAX_QUERY_TERMS)return new String[0];
  try{PublicWeb.validate(new URI("https://"+u));PublicWeb.validate(new URI("https://"+v));return new String[]{u,v,q};}catch(Exception e){return new String[0];}
 }
 static ResearchPair062.Result run(String[] spec,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(spec.length!=3)return new ResearchPair062.Result(HOLD,null);
  String q=spec[2];JSONArray rows=new JSONArray(),links=new JSONArray();List<List<List<String>>> sides=new ArrayList<>();List<List<Integer>> sideIds=new ArrayList<>();StringBuilder out=new StringBuilder("Porównuję publiczne witryny "+spec[0]+" i "+spec[1]+". Temat: "+q+". Bez ogólnej wyszukiwarki.");
  for(String domain:Arrays.asList(spec[0],spec[1])){
   ResearchStop059.check();ResearchPair062.Result r=SiteQuestion066.run(new String[]{domain,q},progress,(url,t,body)->preview.show(url,domain+" — "+t,body.replace("źródło [S","odczyt [R")),3);
   ResearchStop059.check();out.append("\n"+domain+":");boolean added=false;List<List<String>> side=new ArrayList<>();List<Integer> ids=new ArrayList<>();sides.add(side);sideIds.add(ids);
   JSONArray values=r.evidence==null?null:r.evidence.optJSONArray("read_sources");
   if(values!=null)for(int j=0;j<Math.min(2,values.length());j++){
    JSONObject row=values.getJSONObject(j);List<String> parts=ResearchAudit059.quoted(row);if(parts.isEmpty())continue;
    rows.put(row);links.put(row.getString("url"));int n=rows.length();side.add(parts);ids.add(n);added=true;
    out.append("\n[S"+n+"] "+row.getString("url"));for(String p:parts)out.append("\n• „"+p+"”");
   }
   if(!added)out.append("\nNie potwierdziłem pasującego tekstu w dostępnych odczytach tej witryny.");
  }
  if(rows.length()==0)return new ResearchPair062.Result(out.append("\nNie potwierdziłem porównania; nie zgaduję.").toString(),null);
  if(sides.get(0).isEmpty()||sides.get(1).isEmpty())out.append("\nJedna witryna nie dała porównywalnego odczytu. Nie wybieram zwycięzcy.");
  else{
   Set<String> concrete=new LinkedHashSet<>();String fallback="";
   for(int i=0;i<sides.get(0).size();i++)for(int j=0;j<sides.get(1).size();j++){
    String summary=ResearchChecks059.pairSummary(sideIds.get(0).get(i),sides.get(0).get(i),sideIds.get(1).get(j),sides.get(1).get(j));if(fallback.isEmpty())fallback=summary;if(!summary.startsWith("Nie rozpoznałem"))concrete.add(summary);
   }
   if(concrete.isEmpty())out.append("\n"+fallback);else for(String summary:concrete)out.append("\n"+summary);
  }
  out.append("\nTo literalne porównanie dostępnych fragmentów, nie potwierdzona aktualna oferta ani niezależna ocena przewagi.");
  return new ResearchPair062.Result(out.toString(),new JSONObject().put("kind","research").put("sources",links).put("read_sources",rows).put("research_bundle",true).put("compare_topic067",q).put("compare_sites067",new JSONArray(Arrays.asList(spec[0],spec[1]))));
 }
}
