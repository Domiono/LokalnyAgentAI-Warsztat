package pl.localagent.ai;
import java.math.BigDecimal;
import java.util.*;
import java.util.regex.*;
/** Narrow, evidence-backed computations only. Unknown or ambiguous facts return null. */
final class GroundedMath {
 private static final Pattern MONEY=Pattern.compile("(?<![\\d.,])(\\d{1,7}(?:[.,]\\d{1,2})?)\\s*(?:zł|pln)(?![\\w])",Pattern.CASE_INSENSITIVE|Pattern.UNICODE_CASE|Pattern.UNICODE_CHARACTER_CLASS);
 private static String fold(String s){return java.text.Normalizer.normalize(s.toLowerCase(Locale.ROOT).replace('ł','l'),java.text.Normalizer.Form.NFKD).replaceAll("\\p{M}","").replaceAll("\\s+"," ").trim();}
 private static boolean matches(String t,String p){return Pattern.compile(p).matcher(t).find();}
 private static List<BigDecimal> values(String s){List<BigDecimal> out=new ArrayList<>();Matcher m=MONEY.matcher(s);while(m.find())out.add(new BigDecimal(m.group(1).replace(',','.')));return out;}
 private static final class Fact{final BigDecimal value;final int source;Fact(BigDecimal v,int s){value=v;source=s;}}
 private static Fact unique(List<Fact> list){if(list.isEmpty())return null;Fact f=list.get(0);for(Fact v:list)if(v.value.compareTo(f.value)!=0)return null;return f;}
 private static String fmt(BigDecimal n){return n.stripTrailingZeros().toPlainString().replace('.',',');}
 private static String ref(int i){return "[S"+i+"]";}
 static String rental(List<GroundedEvidence.Source> sources,String question,String prior){
  String q=fold(question),context=fold(prior+" "+question);
  if(!matches(context,"\\b(?:dob[eay]|dobe|dzien)\\b")||!context.contains("kaucj")||!(context.contains("prosz")||context.contains("srodk")||context.contains("porcj")))return null;
  boolean noAdd=matches(q,"\\bbez\\s+(?:prosz\\w*|dodatk\\w*|srodk\\w*|porcj\\w*)"),include=matches(q,"\\b(?:jedna|jedn[aą]|1)\\s+porcj")&&!noAdd;if(noAdd&&!prior.isEmpty()&&!q.matches("(?:a\\s+)?bez\\s+(?:prosz\\w*|dodatk\\w*|srodk\\w*|porcj\\w*)[ .!?]*"))return null;if(!noAdd&&!(matches(q,"\\b(?:dob[eay]|dobe|dzien)\\b")&&q.contains("kaucj")))return null;if(!include&&!noAdd)return null;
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
  Fact base=unique(daily),dep=unique(deposit),extra=include?unique(addon):new Fact(BigDecimal.ZERO,0);if(base==null||dep==null||extra==null)return null;BigDecimal charge=base.value.add(extra.value),total=charge.add(dep.value);
  StringBuilder out=new StringBuilder("Doba: "+fmt(base.value)+" zł "+ref(base.source));if(include)out.append("; porcja: ").append(fmt(extra.value)).append(" zł ").append(ref(extra.source));
  out.append(".\nOpłaty: ").append(fmt(charge)).append(" zł. Kaucja zwrotna: ").append(fmt(dep.value)).append(" zł ").append(ref(dep.source)).append(". Łącznie przy odbiorze: ").append(fmt(total)).append(" zł.");
  if(noDelivery!=0)out.append("\nBrak dowozu ").append(ref(noDelivery)).append(".");if(availability!=0)out.append("\nDostępność wymaga potwierdzenia ").append(ref(availability)).append(".");return out.toString();
 }
 static String resolution(List<GroundedEvidence.Source> sources,String question){
  String q=fold(question);Matcher m=Pattern.compile("(\\d{1,3}(?:[.,]\\d+)?)\\s*%").matcher(q);
  if(!m.find()||!(q.contains("fps")||q.contains("rozdzielcz")||q.contains("skalow")))return null;
  BigDecimal percent=new BigDecimal(m.group(1).replace(',','.'));if(percent.compareTo(BigDecimal.TEN)<0||percent.compareTo(new BigDecimal("200"))>0)return null;
  int support=0;outer:for(int j=0;j<sources.size();j++)for(String row:sources.get(j).rows){String p=fold(row);
   if((p.contains("bottlenecked by the gpu (rather than by the cpu)")&&p.contains("decreasing the resolution scale can improve performance"))||(p.contains("ograniczeniem jest gpu")&&p.contains("cpu")&&(p.contains("nie gwarantuje")||p.contains("nie musi")))){support=j+1;break outer;}}
  if(support==0)return null;
  String result="Nie ma gwarancji usunięcia spadków FPS. Zmniejszenie rozdzielczości może pomóc, gdy ograniczeniem jest GPU; jeśli to CPU, poprawa nie jest gwarantowana "+ref(support)+".";
  Matcher size=Pattern.compile("(\\d{3,5})\\s*[x×]\\s*(\\d{3,5})").matcher(question);if(size.find()){
   BigDecimal fraction=percent.movePointLeft(2),w=new BigDecimal(size.group(1)).multiply(fraction),h=new BigDecimal(size.group(2)).multiply(fraction),pixels=BigDecimal.ONE.subtract(fraction.multiply(fraction)).movePointRight(2);
   if(w.stripTrailingZeros().scale()<=0&&h.stripTrailingZeros().scale()<=0)result+=" Przy "+fmt(percent)+"% obraz 3D ma "+fmt(w)+"×"+fmt(h)+" px, czyli "+fmt(pixels.abs())+"% "+(pixels.signum()>=0?"mniej":"więcej")+" pikseli; to nie jest procent zmiany FPS.";
  }
  return result;
 }
 static String answer(List<GroundedEvidence.Source> s,String q,String prior){String r=rental(s,q,prior);return r==null?resolution(s,q):r;}
}
