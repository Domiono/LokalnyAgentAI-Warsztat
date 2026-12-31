package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** General public table cell comparison by explicit row/column coordinates. */
final class TableResearch065{
 static final String HOLD="Podaj publiczny temat, nazwę wiersza i kolumny, np. „Porównaj tabele w internecie: Silnik Alfa; wiersz wersja podstawowa; kolumna pamięć”. Nie wysyłam prywatnego kontekstu.";
 static final Pattern PREFIX=Pattern.compile("(?iu)^(?:porównaj|porownaj|sprawdź|sprawdz)\\s+tabele\\s+(?:w internecie|w sieci)\\s*:");
 static final Pattern PRIVATE=Pattern.compile("\\b(?:moj\\w*|twoj\\w*|nasz\\w*|prywatn\\w*|projekt\\w*|plik\\w*|dane|konto\\w*|adres\\w*|hasl\\w*|bob|lokalnyagentai|token|pesel)\\b");
 static String[] request(String text){
  if(text==null)return null;Matcher m=PREFIX.matcher(text.trim());if(!m.find())return null;if(text.length()>230)return new String[0];
  String[] bits=text.trim().substring(m.end()).replaceAll("[ .!?]+$","").split(";",-1);if(bits.length!=3)return new String[0];
  Matcher row=Pattern.compile("(?iu)\\s*wiersz\\s+(.+)").matcher(bits[1]),col=Pattern.compile("(?iu)\\s*kolumna\\s+(.+)").matcher(bits[2]);
  if(!row.matches()||!col.matches())return new String[0];
  String[] v={bits[0],row.group(1),col.group(1)};
  for(int i=0;i<v.length;i++){v[i]=ResearchPair062.safe(v[i].trim().replaceAll("\\s+"," "));if(v[i]==null||PRIVATE.matcher(ResearchPolicy.fold(v[i])).find())return new String[0];}
  return ResearchRefine061.safe(String.join(" ",v))==null?new String[0]:v;
 }
 static JSONObject select(PublicWeb.Page page,String topic,String rowName,String column)throws Exception{
  Set<String> keys=PageEvidence.localKeys(topic);if(keys.isEmpty())return null;
  List<String> context=new ArrayList<>(page.body);context.add(page.title);boolean match=false;
  for(PageEvidence.Scored hit:PageEvidence.matches(context,keys,true))if(hit.found.equals(keys)){match=true;break;}
  if(!match||page.tableCapture==null||page.tableCapture.limited||page.tableCapture.skipped!=0)return null;
  List<List<List<String>>> tables=page.tableCapture.tables;
  if(tables.size()<1||tables.size()>2)return null;JSONObject found=null;
  for(int t=0;t<tables.size();t++){
   List<List<String>> rows=tables.get(t);if(rows.size()<2||rows.size()>8)return null;
   int width=rows.get(0).size();if(width<2||width>6)return null;
   for(List<String> r:rows){if(r.size()!=width)return null;for(String v:r)if(v==null||v.length()>80)return null;}
   List<Integer> cols=new ArrayList<>(),matches=new ArrayList<>();
   for(int j=1;j<width;j++)if(ResearchPolicy.fold(rows.get(0).get(j)).equals(ResearchPolicy.fold(column)))cols.add(j);
   if(cols.isEmpty())continue;
   for(int i=1;i<rows.size();i++)if(ResearchPolicy.fold(rows.get(i).get(0)).equals(ResearchPolicy.fold(rowName)))matches.add(i);
   if(matches.isEmpty())continue;
   if(cols.size()!=1||matches.size()!=1||found!=null)return null;int i=matches.get(0),j=cols.get(0);String value=rows.get(i).get(j);if(value.trim().isEmpty())return null;
   found=new JSONObject().put("table",t+1).put("row",i+1).put("column",j+1).put("header",rows.get(0).get(j)).put("row_label",rows.get(i).get(0)).put("value",value);
  }
  return found;
 }
 static ResearchPair062.Result run(String[] spec,PublicResearch.Progress progress,PublicResearch.Preview preview)throws Exception{
  if(spec.length!=3)return new ResearchPair062.Result(HOLD,null);
  String topic=spec[0],row=spec[1],col=spec[2],q=String.join(" ",spec);
  progress.report("Szukam publicznych tabel…");long deadline=System.nanoTime()+55_000_000_000L;JSONObject found;
  try{found=PublicSearch.search(q);}catch(ResearchStop059.Cancelled e){throw e;}catch(Exception e){found=new JSONObject();}
  Set<String> seen=new HashSet<>(),hosts=new HashSet<>(),blocked=new HashSet<>(),values=new HashSet<>();JSONArray links=new JSONArray(),rows=new JSONArray();int tries=0;
  StringBuilder out=new StringBuilder(topic+": pierwszy wiersz tabeli — kolumna „"+col+"”, pierwsza kolumna — wiersz „"+row+"”. Porównuję dosłowne komórki z odczytanych tabel.");
  for(JSONObject candidate:PublicResearch.ordered(found.optJSONArray("links"))){
   if(tries>=5||rows.length()>=3||System.nanoTime()>deadline)break;
   String url=candidate.optString("url"),key=PublicResearch.resourceKey(url),host=PublicResearch.host(url);if(key==null||!seen.add(key)||hosts.contains(host)||blocked.contains(host))continue;
   tries++;ResearchStop059.check();progress.report("Czytam tabele: "+host);PublicWeb.Page page;
   try{page=PublicWeb.readPage(url);ResearchStop059.check();if(PublicResearch.resourceKey(page.url)==null||!PublicResearch.host(page.url).equals(host))continue;}
   catch(ResearchStop059.Cancelled e){throw e;}catch(PublicWeb.RateLimit e){blocked.add(host);continue;}catch(Exception e){continue;}
   JSONObject cell=select(page,topic,row,col);
   preview.show(page.url,page.title.isEmpty()?"Odczytana strona":page.title,cell==null?"Brak jednoznacznej kompletnej tabeli.":"Potwierdzona komórka: "+cell.getString("value"));
   if(cell==null)continue;hosts.add(host);
   String value=cell.getString("value");values.add(value);
   JSONObject saved=new JSONObject().put("kind","web").put("url",page.url).put("read_at_epoch_ms",CaptureTime053.now()).put("table_capture",WebTables055.json(page.tableCapture)).put("excerpts",new JSONArray().put(value)).put("citation_indexes",new JSONArray()).put("table_cell065",cell);
   if(page.sourceDates065.length()>0)saved.put("source_dates065",page.sourceDates065);if(page.sourceIdentity065.length()>0)saved.put("source_identity065",page.sourceIdentity065);
   links.put(page.url);rows.put(saved);out.append("\n[S"+rows.length()+"] "+page.url+"\nTabela "+cell.getInt("table")+", wiersz "+cell.getInt("row")+", kolumna "+cell.getInt("column")+": „"+value+"”");
  }
  ResearchStop059.check();
  if(rows.length()>=2)out.append(values.size()==1?"\nWartości mają identyczny zapis.":"\nWartości różnią się zapisem; nie zakładam zgodności jednostek, dat ani znaczenia.");
  else out.append("\nNie mam dwóch jednoznacznych odczytów z różnych domen.");
  out.append("\nTo widoczne komórki, nie pełne strony ani potwierdzona aktualność.");
  JSONObject anchor=rows.length()==0?null:new JSONObject().put("kind","research").put("sources",links).put("read_sources",rows).put("research_bundle",true).put("table_research065",true);
  return new ResearchPair062.Result(out.toString(),anchor);
 }
}
