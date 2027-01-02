package pl.localagent.ai;
import java.math.BigDecimal;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Compare bounded exact saved table cells, without inferring semantic roles or truth. */
final class TableComparison075 {
 private static final int MAX_PAIRS=6;
 private static TableSchema075.V value(String c,String label){return TableSchema075.value(c,label);}
 private static boolean flagged(JSONObject r){return r!=null&&"web".equals(r.opt("kind"))&&Boolean.TRUE.equals(r.opt("table_rows069"));}
 private static final class Row {
  final int table,row;final List<String> labels,cells;final List<Integer> columns;final List<TableSchema075.V> values;final List<String> headerUnits;
  Row(int t,int r,List<String> h,List<String> c,List<Integer> idx,List<TableSchema075.V> v,List<String> hs){table=t;row=r;labels=h;cells=c;columns=idx;values=v;headerUnits=hs;}
  JSONObject ref(int j)throws JSONException{int c=columns.get(j);return new JSONObject().put("table",table).put("row",row).put("column",c+1).put("labels",new JSONArray(labels)).put("cells",new JSONArray(cells)).put("value",cells.get(c)).put("unit",values.get(j).unit).put("unit_origin",headerUnits.get(c)!=null&&!TableSchema075.MEASURE.matcher(cells.get(c)).matches()?"header_scope075":"cell");}
 }
 private static Map<List<String>,Map<List<List<String>>,Row>> eligible(JSONObject r){
  if(!flagged(r))return null;
  JSONObject t=r.optJSONObject("table_capture");if(t==null||!Boolean.FALSE.equals(t.opt("limited"))||!(t.opt("skipped") instanceof Integer||t.opt("skipped") instanceof Long)||t.optLong("skipped",-1)!=0)return null;
  JSONArray tables=t.optJSONArray("tables");if(tables==null||tables.length()<1||tables.length()>2)return null;
  Set<Integer> sc=TableSchema075.scopes(t);if(sc==null)return null;
  Map<List<String>,Map<List<List<String>>,Row>> groups=new LinkedHashMap<>();
  for(int ti=0;ti<tables.length();ti++){
   JSONArray rows=tables.optJSONArray(ti);if(rows==null||rows.length()<2||rows.length()>8)return null;
   List<List<String>> cellsList=new ArrayList<>();int width=-1;
   for(int ri=0;ri<rows.length();ri++){
    JSONArray cells=rows.optJSONArray(ri);if(cells==null||cells.length()<2||cells.length()>6||(width!=-1&&width!=cells.length()))return null;width=cells.length();
    List<String> c=new ArrayList<>();for(int j=0;j<width;j++){Object raw=cells.opt(j);if(!(raw instanceof String))return null;String x=(String)raw;if(x.isEmpty()||x.length()>80||!x.equals(PublicResearch.normalizeQuote067(x))||!ResearchReport068.safe(x))return null;c.add(x);}
    cellsList.add(c);
   }
   List<String> h=cellsList.get(0);if(new HashSet<>(h).size()!=width)return null;for(String x:h)if(value(x,null)!=null)return null;
   List<String> hs=TableSchema075.labels(h,sc.contains(ti+1));List<String> order=new ArrayList<>(h);Collections.sort(order);List<Integer> idx=new ArrayList<>();for(String x:order)idx.add(h.indexOf(x));
   if(groups.containsKey(order)){groups.put(order,null);continue;}
   Map<List<List<String>>,Row> keys=new LinkedHashMap<>();
   for(int ri=1;ri<cellsList.size();ri++){
    List<String> cells=cellsList.get(ri);List<TableSchema075.V> vals=new ArrayList<>();List<List<String>> key=new ArrayList<>();boolean measure=false,text=false,bad=false;
    for(int col:idx){String x=cells.get(col);TableSchema075.V v=value(x,hs.get(col));vals.add(v);bad|=hs.get(col)!=null&&v==null;
     // Explicit header role stays known for an invalid cell, but never
     // interpret its value. Record this identity as unusable before skipping.
     String role=v==null?null:v.unit;
     if(role==null&&hs.get(col)!=null){Matcher hunit=TableSchema075.HEADER.matcher(hs.get(col));if(!hunit.matches())return null;role=hunit.group(2);}
     if(role==null){text|=x.codePoints().anyMatch(Character::isLetter);key.add(Arrays.asList("k",x));}else{measure=true;key.add(Arrays.asList("v",role));}}
    if(!measure||!text)continue;if(bad||keys.containsKey(key)){keys.put(key,null);continue;}
    keys.put(key,new Row(ti+1,ri+1,h,cells,idx,vals,hs));
   }
   groups.put(order,keys);
  }
  return groups;
 }
 static JSONArray compare(JSONObject left,JSONObject right){
  try{
   Map<List<String>,Map<List<List<String>>,Row>> a=eligible(left),b=eligible(right);List<JSONObject> out=new ArrayList<>();
   if(a==null||b==null)return new JSONArray();
   for(Map.Entry<List<String>,Map<List<List<String>>,Row>> g:a.entrySet()){
    Map<List<List<String>>,Row> ar=g.getValue(),br=b.get(g.getKey());if(ar==null||br==null)continue;
    for(Map.Entry<List<List<String>>,Row> e:ar.entrySet()){
     Row x=e.getValue(),y=br.get(e.getKey());if(x==null||y==null)continue;
     for(int j=0;j<x.values.size();j++){
      TableSchema075.V v=x.values.get(j),w=y.values.get(j);if(v==null||w==null||!v.unit.equals(w.unit))continue;
      out.add(new JSONObject().put("label",g.getKey().get(j)).put("state",v.number.compareTo(w.number)==0?"same_value":"different_values").put("left",x.ref(j)).put("right",y.ref(j)));if(out.size()>MAX_PAIRS)return new JSONArray();
     }
    }
   }
   out.sort(Comparator.comparingInt((JSONObject x)->x.optJSONObject("left").optInt("table"))
     .thenComparingInt(x->x.optJSONObject("left").optInt("row")).thenComparingInt(x->x.optJSONObject("left").optInt("column"))
     .thenComparingInt(x->x.optJSONObject("right").optInt("table")).thenComparingInt(x->x.optJSONObject("right").optInt("row")).thenComparingInt(x->x.optJSONObject("right").optInt("column")));
   return new JSONArray(out);
  }catch(Exception invalid){return new JSONArray();}
 }
 private static String quote(String s){return "„"+s+"”";}
 private static String row(JSONArray a)throws JSONException{List<String> s=new ArrayList<>();for(int i=0;i<a.length();i++)s.add(quote(a.getString(i)));return String.join(" | ",s);}
 static String report(int i,JSONObject left,int j,JSONObject right){
  if(!flagged(left)||!flagged(right))return "";
  JSONArray pairs=compare(left,right);if(pairs.length()==0)return "Nie znalazłem jednoznacznie odpowiadających sobie komórek w zapisanych tabelach. Nie wnioskuję o zgodności ani sprzeczności.";
  StringBuilder out=new StringBuilder("Porównuję zapisane komórki tabel o tych samych etykietach pierwszego wiersza, identycznych pozostałych komórkach identyfikujących wiersz i jednakowych jawnych jednostkach.");
  try{
   for(int p=0;p<pairs.length();p++){JSONObject pair=pairs.getJSONObject(p);
    out.append("\n").append("same_value".equals(pair.getString("state"))?"Ta sama zadeklarowana wartość":"Różne zadeklarowane wartości").append(": ").append(quote(pair.getString("label"))).append(".");
    for(int k=0;k<2;k++){JSONObject v=pair.getJSONObject(k==0?"left":"right");
     out.append("\n[S").append(k==0?i:j).append("] Tabela ").append(v.getInt("table")).append(", wiersz ").append(v.getInt("row")).append(", kolumna ").append(v.getInt("column")).append(": ").append(quote(v.getString("value")));
     if("header_scope075".equals(v.getString("unit_origin")))out.append("\nJednostka z jawnego nagłówka kolumny: ").append(quote(v.getString("unit"))).append(".");
     out.append("\nPierwszy wiersz: ").append(row(v.getJSONArray("labels"))).append("; komórki: ").append(row(v.getJSONArray("cells")));
    }
   }
  }catch(JSONException invalid){return "Nie potwierdziłem zapisanych tabel.";}
  return out.append("\nTo dokładne porównanie zapisanych deklaracji, nie dowód prawdziwości, aktualności, niezależności ani sprzeczności źródeł. Nie pobierałem stron ponownie.").toString();
 }
}
