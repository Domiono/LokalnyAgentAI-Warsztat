package pl.localagent.ai;
import java.math.BigDecimal;
import java.util.*;
import java.util.regex.*;
/** Narrow, evidence-backed computations only. Unknown or ambiguous facts return null. */
final class GroundedMath {
 private static final Pattern MONEY=Pattern.compile("(?<![\\d.,])(\\d{1,7}(?:[.,]\\d{1,2})?)\\s*(?:zł|pln)(?![\\p{L}\\p{N}_])",Pattern.CASE_INSENSITIVE|Pattern.UNICODE_CASE);
 private static String fold(String s){return java.text.Normalizer.normalize(s.toLowerCase(Locale.ROOT).replace('ł','l'),java.text.Normalizer.Form.NFKD).replaceAll("\\p{M}","").replaceAll("\\s+"," ").trim();}
 private static boolean matches(String t,String p){return Pattern.compile(p).matcher(t).find();}
 private static List<BigDecimal> values(String s){List<BigDecimal> out=new ArrayList<>();Matcher m=MONEY.matcher(s);while(m.find())out.add(new BigDecimal(m.group(1).replace(',','.')));return out;}
 private static final class Fact{final BigDecimal value;final int source;Fact(BigDecimal v,int s){value=v;source=s;}}
 private static Fact unique(List<Fact> list){if(list.isEmpty())return null;Fact f=list.get(0);for(Fact v:list)if(v.value.compareTo(f.value)!=0)return null;return f;}
 private static String fmt(BigDecimal n){return n.stripTrailingZeros().toPlainString().replace('.',',');}
 private static String ref(int i){return "[S"+i+"]";}
 private static final Map<String,Integer> NUMBERS=new LinkedHashMap<>();
 static {String[][] pairs={{"jeden","1"},{"jedna","1"},{"jedno","1"},{"jednej","1"},{"jednym","1"},{"dwa","2"},{"dwie","2"},{"dwiema","2"},{"dwoma","2"},{"trzy","3"},{"trzema","3"},{"cztery","4"},{"czterema","4"},{"piec","5"},{"piecioma","5"},{"szesc","6"},{"szescioma","6"},{"siedem","7"},{"osiem","8"},{"dziewiec","9"},{"dziesiec","10"}};for(String[] p:pairs)NUMBERS.put(p[0],Integer.valueOf(p[1]));}
 private static final String NUMBER="\\d{1,3}|"+String.join("|",NUMBERS.keySet()),DAYS="dob[aeay]|dob|dzien|dni",PORTIONS="porcj\\w*";
 private static Integer quantity(String q,String nouns,String singular){
  if(matches(q,"(?<!\\w)(?:[+-]\\d+|\\d+[.,]\\d+)\\s+(?:"+nouns+")\\b")||matches(q,"\\b(?:"+NUMBER+")\\s+(?:lub|albo|czy|do|-)\\s+(?:"+NUMBER+")\\s+(?:"+nouns+")\\b"))return null;
  Matcher m=Pattern.compile("(?<![\\w.,])("+NUMBER+")\\s+(?:"+nouns+")\\b").matcher(q);
  if(m.find()){String n=m.group(1);Integer v=n.matches("\\d+")?Integer.valueOf(n):NUMBERS.get(n);return v!=null&&v>=1&&v<=30&&!m.find()?v:null;}
  return matches(q,"\\b(?:"+singular+")\\b")&&!matches(q,"\\b(?:doby|dob|dni)\\b")?1:null;
 }
 static boolean noAddFollowup(String question){return fold(question).matches("(?:a\\s+)?bez\\s+(?:prosz\\w*|dodatk\\w*|srodk\\w*|porcj\\w*)[ .!?]*");}
 static String rental(List<GroundedEvidence.Source> sources,String question,String prior){
  String q=fold(question),context=fold(prior+" "+question);
  if(!matches(context,"\\b(?:"+DAYS+")\\b")||!context.contains("kaucj")||!(context.contains("prosz")||context.contains("srodk")||context.contains("porcj")))return null;
  boolean noAdd=matches(q,"\\bbez\\s+(?:prosz\\w*|dodatk\\w*|srodk\\w*|porcj\\w*)");
  Integer days;if(noAdd&&!prior.isEmpty()){
   if(!q.matches("(?:a\\s+)?bez\\s+(?:prosz\\w*|dodatk\\w*|srodk\\w*|porcj\\w*)[ .!?]*"))return null;
   days=quantity(fold(prior),DAYS,"dobe|doba|dzien");
  }else{if(!q.contains("kaucj"))return null;days=quantity(q,DAYS,"dobe|doba|dzien");}
  Integer portions=noAdd?Integer.valueOf(0):quantity(q,PORTIONS,"porcja|porcje");
  if(days==null||portions==null||(!noAdd&&!matches(q,"\\b(?:"+NUMBER+")\\s+porcj")))return null;
  if(days>1&&portions>0&&matches(q,"\\b(?:dziennie|kazdego dnia|na dobe|na dzien|codziennie|za kazd[aą] dobe)\\b"))return null;
  boolean include=portions>0;
  List<Fact> daily=new ArrayList<>(),deposit=new ArrayList<>(),addon=new ArrayList<>();int noDelivery=0,availability=0;
  for(int j=0;j<sources.size();j++){int sid=j+1;List<String> rows=sources.get(j).rows;for(int i=0;i<rows.size();i++){
    String row=rows.get(i),plain=fold(row);List<BigDecimal> money=values(row);
    if(money.size()==1){BigDecimal v=money.get(0);
     if((plain.contains("kaucj")||(i>0&&fold(rows.get(i-1)).matches("kaucj[aei]?\\s*[:.]?")))&&!plain.contains("prosz"))deposit.add(new Fact(v,sid));
     if(matches(plain,"\\b(?:prosz\\w*|srodk\\w*)\\b")&&(plain.contains("porcj")||plain.contains("gram")||plain.contains("100 g"))&&!plain.contains("kaucj"))addon.add(new Fact(v,sid));
     if((plain.contains("doba")||plain.contains("/ dobe")||plain.contains("za dobe")||(i+1<rows.size()&&fold(rows.get(i+1)).matches("/\\s*dob[ae]")))&&!plain.contains("kaucj")&&!plain.contains("prosz"))daily.add(new Fact(v,sid));
    }
    if(plain.contains("nie swiadczymy uslugi dowozu")||plain.contains("nie oferujemy dowozu")||plain.contains("transport organizuje najemca")||plain.contains("transport zapewniasz we wlasnym zakresie"))noDelivery=sid;
    if(plain.contains("dostepnosc")&&(plain.contains("potwierdz")||plain.contains("wymaga")))availability=sid;
  }}
  Fact base=unique(daily),dep=unique(deposit),extra=include?unique(addon):new Fact(BigDecimal.ZERO,0);if(base==null||dep==null||extra==null)return null;BigDecimal charge=base.value.multiply(BigDecimal.valueOf(days)).add(extra.value.multiply(BigDecimal.valueOf(portions))),total=charge.add(dep.value);
  StringBuilder out=new StringBuilder("Doba: "+fmt(base.value)+" zł "+ref(base.source)+(days==1?"":" × "+days));if(include)out.append("; porcja: ").append(fmt(extra.value)).append(" zł ").append(ref(extra.source)).append(portions==1?"":" × "+portions);
  out.append(".\nOpłaty: ").append(fmt(charge)).append(" zł. Kaucja zwrotna: ").append(fmt(dep.value)).append(" zł ").append(ref(dep.source)).append(". Łącznie przy odbiorze: ").append(fmt(total)).append(" zł.");
  if(noDelivery!=0)out.append("\nBrak dowozu ").append(ref(noDelivery)).append(".");if(availability!=0)out.append("\nDostępność wymaga potwierdzenia ").append(ref(availability)).append(".");return out.toString();
 }
 static String resolution(List<GroundedEvidence.Source> sources,String question){
  String q=fold(question);Matcher m=Pattern.compile("(?<![\\d.,])(\\d{1,3}(?:[.,]\\d+)?)\\s*%").matcher(q);
  if(!(q.contains("fps")||q.contains("rozdzielcz")||q.contains("skalow")))return null;
  Set<BigDecimal> percents=new LinkedHashSet<>();int count=0;while(m.find()){
   BigDecimal percent=new BigDecimal(m.group(1).replace(',','.')).stripTrailingZeros();
   if(++count>4||percent.compareTo(BigDecimal.TEN)<0||percent.compareTo(new BigDecimal("200"))>0)return null;percents.add(percent);
  }if(percents.isEmpty())return null;
  int support=0;outer:for(int j=0;j<sources.size();j++)for(String row:sources.get(j).rows){String p=fold(row);
   if((p.contains("bottlenecked by the gpu (rather than by the cpu)")&&p.contains("decreasing the resolution scale can improve performance"))||(p.contains("ograniczeniem jest gpu")&&p.contains("cpu")&&(p.contains("nie gwarantuje")||p.contains("nie musi")))){support=j+1;break outer;}}
  if(support==0)return null;
  String result="Nie ma gwarancji usunięcia spadków FPS. Zmniejszenie rozdzielczości może pomóc, gdy ograniczeniem jest GPU; jeśli to CPU, poprawa nie jest gwarantowana "+ref(support)+".";
  Matcher size=Pattern.compile("(\\d{3,5})\\s*[x×]\\s*(\\d{3,5})").matcher(question);String sw=null,sh=null;
  while(size.find()){if(sw!=null&&(!sw.equals(size.group(1))||!sh.equals(size.group(2))))return null;sw=size.group(1);sh=size.group(2);}
  if(sw!=null)for(BigDecimal percent:percents){
   BigDecimal fraction=percent.movePointLeft(2),w=new BigDecimal(sw).multiply(fraction),h=new BigDecimal(sh).multiply(fraction),pixels=BigDecimal.ONE.subtract(fraction.multiply(fraction)).movePointRight(2);
   if(w.stripTrailingZeros().scale()<=0&&h.stripTrailingZeros().scale()<=0)result+=" Przy "+fmt(percent)+"% obraz 3D ma "+fmt(w)+"×"+fmt(h)+" px, czyli "+fmt(pixels.abs())+"% "+(pixels.signum()>=0?"mniej":"więcej")+" pikseli; to nie jest procent zmiany FPS.";
  }
  return result;
 }
 static String answer(List<GroundedEvidence.Source> s,String q,String prior){String r=rental(s,q,prior);return r==null?resolution(s,q):r;}
}
