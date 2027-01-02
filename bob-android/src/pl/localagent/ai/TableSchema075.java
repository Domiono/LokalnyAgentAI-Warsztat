package pl.localagent.ai;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Exact explicit column-scope evidence and exact dated-row admission; no authority or network. */
final class TableSchema075 {
 static final String UNITS="KiB|MiB|GiB|KB|MB|GB|TB|mm|cm|m|km|mg|g|kg|Hz|kHz|MHz|GHz|ms|s|W|kW|V|A|L|mL|PLN|zł|%|fps|count";
 static final String NUMBER="-?(?:0|[1-9][0-9]{0,8})(?:[.,][0-9]{1,6})?";
 static final Pattern MEASURE=Pattern.compile("("+NUMBER+") ("+UNITS+")"), HEADER=Pattern.compile("([^()]{1,64}) \\((" +UNITS+")\\)"),DATE=Pattern.compile("(?<![\\p{L}\\p{N}_-])[0-9]{4}-[0-9]{2}-[0-9]{2}(?![\\p{L}\\p{N}_-])");
 static final class V{final BigDecimal number;final String unit;V(BigDecimal n,String u){number=n;unit=u;}}
 static V value(String cell,String label){
  Matcher h=label==null?null:HEADER.matcher(label),m=MEASURE.matcher(cell);boolean scoped=h!=null&&h.matches();String n,u;
  if(m.matches()){n=m.group(1);u=m.group(2);if(scoped&&!u.equals(h.group(2)))return null;}
  else if(scoped&&cell.matches(NUMBER)){n=cell;u=h.group(2);}else return null;
  if(u.equals("count")&&!n.matches("(?:0|[1-9][0-9]{0,8})"))return null;
  return new V(new BigDecimal(n.replace(',','.')),u);
 }
 static boolean validDate(String s){if(!DATE.matcher(s).matches()||s.startsWith("0000"))return false;try{return LocalDate.parse(s).toString().equals(s);}catch(Exception e){return false;}}
 static Set<Integer> scopes(JSONObject c){
  if(c==null)return null;JSONArray t=c.optJSONArray("tables");if(t==null)return null;
  Set<Integer> out=new HashSet<>();if(!c.has("header_scope075"))return out;JSONArray s=c.optJSONArray("header_scope075");if(s==null)return null;long prior=0;
  for(int i=0;i<s.length();i++){Object n=s.opt(i);if(!(n instanceof Integer||n instanceof Long))return null;long z=((Number)n).longValue();if(z<=prior||z>t.length())return null;prior=z;out.add((int)z);}return out;
 }
 static List<String> labels(List<String> cells,boolean scoped){List<String> out=new ArrayList<>();for(String c:cells)out.add(scoped&&HEADER.matcher(c).matches()?c:null);return out;}
 static List<JSONObject> matches(JSONObject cap,String q){
  try{
   Matcher date=DATE.matcher(q);if(!date.find())return Collections.emptyList();String ds=date.group();if(date.find()||!validDate(ds))return Collections.emptyList();
   String rem=DATE.matcher(q).replaceAll(" ");ResearchNumbers066 nums=new ResearchNumbers066(rem);Set<String> keys=PageEvidence.localKeys(rem);
   if(nums.active()||keys.size()<1||keys.size()>PageEvidence.MAX_QUERY_TERMS)return Collections.emptyList();
   Set<Integer> sc=scopes(cap);if(sc==null||sc.isEmpty()||!Boolean.FALSE.equals(cap.opt("limited"))||!(cap.opt("skipped") instanceof Integer||cap.opt("skipped") instanceof Long)||cap.optLong("skipped",-1)!=0)return Collections.emptyList();
   JSONArray tables=cap.getJSONArray("tables");if(tables.length()<1||tables.length()>2)return Collections.emptyList();
   List<JSONObject> out=new ArrayList<>();
   for(int ti=0;ti<tables.length();ti++){if(!sc.contains(ti+1))continue;JSONArray rows=tables.optJSONArray(ti);if(rows==null||rows.length()<2||rows.length()>8)return Collections.emptyList();
    List<List<String>> rr=new ArrayList<>();int width=-1;
    for(int ri=0;ri<rows.length();ri++){
     JSONArray cells=rows.optJSONArray(ri);if(cells==null||cells.length()<2||cells.length()>6||(width!=-1&&width!=cells.length()))return Collections.emptyList();width=cells.length();List<String> cr=new ArrayList<>();
     for(int k=0;k<width;k++){Object o=cells.opt(k);if(!(o instanceof String))return Collections.emptyList();String x=(String)o;if(x.isEmpty()||x.length()>80||!x.equals(PublicResearch.normalizeQuote067(x))||!ResearchReport068.safe(x))return Collections.emptyList();cr.add(x);}rr.add(cr);
    }
    List<String> h=rr.get(0);if(new HashSet<>(h).size()!=width)return Collections.emptyList();List<String> hs=labels(h,true);if(!hs.stream().anyMatch(Objects::nonNull))continue;
    for(int ri=1;ri<rr.size();ri++){
     List<String> cells=rr.get(ri);int dc=-1,nDates=0;for(int k=0;k<width;k++)if(DATE.matcher(cells.get(k)).find()){dc=k;nDates++;}
     if(nDates!=1||!cells.get(dc).equals(ds))continue;
     List<V> vals=new ArrayList<>();boolean have=false,bad=false;for(int k=0;k<width;k++){V v=value(cells.get(k),hs.get(k));vals.add(v);have|=v!=null;bad|=hs.get(k)!=null&&v==null;}if(!have||bad)continue;
     Set<String> rowWords=new HashSet<>();for(int k=0;k<width;k++)if(k!=dc&&vals.get(k)==null)rowWords.addAll(PageEvidence.localWords(cells.get(k),false));
     Set<String> rowHits=new HashSet<>(keys);rowHits.retainAll(rowWords);if(rowHits.isEmpty())continue;
     Set<String> missing=new HashSet<>(keys);missing.removeAll(rowHits);
     if(!missing.isEmpty()){int matching=0;for(int k=0;k<width;k++)if(hs.get(k)!=null&&vals.get(k)!=null){Matcher m=HEADER.matcher(hs.get(k));if(m.matches()&&PageEvidence.localWords(m.group(1),false).containsAll(missing))matching++;}if(matching!=1)continue;}
     JSONArray columns=new JSONArray();for(int k=0;k<width;k++)if(hs.get(k)!=null&&vals.get(k)!=null)columns.put(new JSONObject().put("column",k+1).put("label",hs.get(k)).put("unit",vals.get(k).unit).put("origin",MEASURE.matcher(cells.get(k)).matches()?"cell":"header_scope075"));
     out.add(new JSONObject().put("table",ti+1).put("row",ri+1).put("cells",new JSONArray(cells)).put("header_labels075",new JSONArray(h)).put("unit_columns075",columns));
    }
   }
   return new ArrayList<>(out.subList(0,Math.min(3,out.size())));
  }catch(Exception invalid){return Collections.emptyList();}
 }
}
