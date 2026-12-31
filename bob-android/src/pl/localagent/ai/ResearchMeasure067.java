package pl.localagent.ai;
import java.math.BigDecimal;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Exact dimension-constrained physical comparison from unambiguous actual matrix citations. */
final class ResearchMeasure067{
 static final String HOLD="Nie potwierdziłem dwóch jednoznacznych, porównywalnych wartości w zgodnych jednostkach. Nie zgaduję różnicy.";
 static final String[][] METRICS={{"masa","masa|masy|waga|wagi|weight","kg|g"},{"dlugosc","dlugosc|dlugosci|length","mm|cm|m"},{"wysokosc","wysokosc|wysokosci|height","mm|cm|m"},{"szerokosc","szerokosc|szerokosci|width","mm|cm|m"},{"moc","moc|mocy|power","kw|w"},{"czas","czas|czasu|duration","sekund|sekundy|s|minut|minuty|min|godzin|godziny|h"}};
 static final Pattern AMBIG=Pattern.compile("\\b(?:od|do|okolo|ok|approx|approximately|roughly|from|up to|nie|not|lub|or|bez|without|zamiast|minimum|maximum|minimaln\\w*|maksymaln\\w*|netto|brutto|zalecan\\w*|szacowan\\w*|szacun\\w*|wazyl\\w*|wczesniej)\\b|\\d\\s*[-–—]\\s*\\d");
 static final String NUM="(?<![\\w.,+-])[0-9]{1,7}(?:[.,][0-9]{1,3})?(?![\\w.,])";
 static String[] metric(String name){for(String[] m:METRICS)if(ResearchPolicy.fold(name).matches(m[1]))return m;return null;}
 static String[] request(String text,JSONObject a){
  if(text==null||a==null||a.optJSONArray("natural_matrix066")==null)return null;
  String t=ResearchPolicy.fold(text).replaceFirst("[ .!?]+$","");
  if(Arrays.asList("ktory jest lzejszy i o ile","ktory jest ciezszy i o ile","o ile roznia sie masa","jaka jest roznica masy").contains(t))return METRICS[0];
  Matcher m=Pattern.compile("(?:jaka jest roznica|o ile roznia sie|porownaj wartosci) (.+)").matcher(t);return m.matches()?metric(m.group(1)):null;
 }
 static final class Value{final BigDecimal n;final String u;Value(BigDecimal n,String u){this.n=n.stripTrailingZeros();this.u=u;}public boolean equals(Object o){return o instanceof Value&&n.compareTo(((Value)o).n)==0&&u.equals(((Value)o).u);}public int hashCode(){return Objects.hash(n,u);}}
 static Value extract(String text,String[] m){
  String t=ResearchPolicy.fold(text);if(AMBIG.matcher(t).find())return null;
  Matcher nums=Pattern.compile(NUM).matcher(t);if(!nums.find()||nums.find())return null;
  Matcher p=Pattern.compile("\\b(?:"+m[1]+")\\s*(?:(?:wynosi|to|is|of)\\s*)?[:=]?\\s*("+NUM+")\\s*("+m[2]+")\\b").matcher(t);
  if(!p.find())return null;BigDecimal n=new BigDecimal(p.group(1).replace(',','.'));String unit=p.group(2);
  String suffix=t.substring(p.end()).trim();
  if(ResearchChecks059.modified(t.substring(0,p.start(1)))||(!suffix.isEmpty()&&"/⁄∕·*^²³".indexOf(suffix.charAt(0))>=0))return null;
  if(m[0].equals("moc")&&(text.trim().length()!=t.length()||!text.trim().substring(p.start(2),p.end(2)).equals(unitLabel(unit))))return null;
  return p.find()||n.signum()<=0||n.compareTo(new BigDecimal("9999999"))>0?null:new Value(n,unit);
 }
 static String unitLabel(String u){return u.equals("kw")?"kW":u.equals("w")?"W":u;}
 static String base(String metric){switch(metric){case "masa":return "kg";case "moc":return "kW";case "czas":return "s";case "dlugosc":case "wysokosc":case "szerokosc":return "m";default:throw new IllegalArgumentException();}}
 static BigDecimal convert(Value v,String metric){
  String factor=null;
  switch(metric){
   case "masa":factor=v.u.equals("kg")?"1":v.u.equals("g")?"0.001":null;break;
   case "moc":factor=v.u.equals("kw")?"1":v.u.equals("w")?"0.001":null;break;
   case "czas":factor=Arrays.asList("s","sekund","sekundy").contains(v.u)?"1":Arrays.asList("min","minut","minuty").contains(v.u)?"60":Arrays.asList("h","godzin","godziny").contains(v.u)?"3600":null;break;
   case "dlugosc":case "wysokosc":case "szerokosc":factor=v.u.equals("m")?"1":v.u.equals("cm")?"0.01":v.u.equals("mm")?"0.001":null;break;
  }
  if(factor==null)throw new IllegalArgumentException();return v.n.multiply(new BigDecimal(factor));
 }
 static String fmt(BigDecimal n){return n.stripTrailingZeros().toPlainString();}
 static String answer(JSONObject a,String[] m){
  try{
   JSONArray cells=a.getJSONArray("natural_matrix066"),urls=a.getJSONArray("sources"),rows=a.getJSONArray("read_sources");
   if(cells.length()<1||cells.length()>4||rows.length()<1||rows.length()>4||rows.length()!=urls.length())return HOLD;
   List<JSONObject> selected=new ArrayList<>();for(int i=0;i<cells.length();i++){JSONObject c=cells.getJSONObject(i);String[] x=metric(c.optString("criterion"));if(x!=null&&x[0].equals(m[0]))selected.add(c);}
   if(selected.size()!=2)return HOLD;
   String[] topics={selected.get(0).getString("topic"),selected.get(1).getString("topic")};
   if(ResearchPair062.safe(topics[0])==null||ResearchPair062.safe(topics[1])==null||ResearchPolicy.fold(topics[0]).equals(ResearchPolicy.fold(topics[1])))return HOLD;
   Value[] values=new Value[2];int[] ids=new int[2];
   for(int i=0;i<2;i++){
    int sid=selected.get(i).optInt("source");if(sid<1||sid>rows.length())return HOLD;ids[i]=sid;
    JSONObject row=rows.getJSONObject(sid-1);String url=urls.getString(sid-1);if(!url.equals(row.optString("url"))||PublicResearch.resourceKey(url)==null)return HOLD;
    Set<Value> found=new HashSet<>();
    for(String v:ResearchAudit059.quoted(row)){
     Set<String> words=ResearchPair062.words(v);if(!words.containsAll(ResearchPair062.words(topics[i]))||words.containsAll(ResearchPair062.words(topics[1-i])))continue;
     Value value=extract(v,m);if(value!=null)found.add(value);else if(Pattern.compile("\\b(?:"+m[1]+")\\b").matcher(ResearchPolicy.fold(v)).find())return HOLD;
    }
    if(found.size()!=1)return HOLD;values[i]=found.iterator().next();
   }
   Value x=values[0],y=values[1];String xu=unitLabel(x.u),yu=unitLabel(y.u),unit=xu,conversion="";
   BigDecimal left=x.n,right=y.n;
   if(!x.u.equals(y.u)){
    unit=base(m[0]);left=convert(x,m[0]);right=convert(y,m[0]);
    conversion="Przeliczenie dokładne: "+fmt(x.n)+" "+xu+" = "+fmt(left)+" "+unit+"; "+fmt(y.n)+" "+yu+" = "+fmt(right)+" "+unit+".\n";
   }
   String label=m[0].equals("dlugosc")?"długość":m[0].equals("wysokosc")?"wysokość":m[0].equals("szerokosc")?"szerokość":m[0];int cmp=left.compareTo(right);
   return topics[0]+": "+fmt(x.n)+" "+xu+" [S"+ids[0]+"]\n"+topics[1]+": "+fmt(y.n)+" "+yu+" [S"+ids[1]+"]\n"+conversion+"Różnica ("+label+"): "+fmt(left.subtract(right).abs())+" "+unit+". "+(cmp==0?"Wartości są równe.":topics[cmp>0?0:1]+" ma większą wartość.")+"\nTo obliczenie z zapisanych cytatów, nie pomiar ani ocena przewagi.";
  }catch(Exception e){return HOLD;}
 }
}
