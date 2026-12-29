package pl.localagent.ai;
import java.text.Normalizer;
import java.util.*;
import java.util.regex.*;
/** Model-free exact-pattern proposals with no project execution or file writes. */
final class OfflineRepair {
 static final class Candidate{
  final int line;final String replacement,cause,verification,kind;
  final CoastingCheck.Case coast;
  Candidate(int line,String replacement,String cause,String verification,String kind,CoastingCheck.Case coast){this.line=line;this.replacement=replacement;this.cause=cause;this.verification=verification;this.kind=kind;this.coast=coast;}
 }
 static String kind(String task){
  String t=Normalizer.normalize(task.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","");
  if(!Pattern.compile("\\b(?:popraw|napraw|znajdz|przyczyn)\\w*\\b").matcher(t).find())return null;
  if(Pattern.compile("\\binterpolacj\\w*\\b").matcher(t).find()&&Pattern.compile("\\bliniow\\w*\\b").matcher(t).find()&&!Pattern.compile("\\b(?:nie|nigdy)\\b.{0,30}\\b(?:biezac\\w*|aktualn\\w*|docelow\\w*)").matcher(t).find()&&Pattern.compile("\\b(?:wadze|wag\\w*)\\s+0\\b.{0,70}\\b(?:biezac\\w*|aktualn\\w*)\\b").matcher(t).find()&&Pattern.compile("\\b(?:przy\\s+)?(?:wadze|wag\\w*)?\\s*1\\b.{0,70}\\bdocelow\\w*\\b").matcher(t).find())return "linear_blend";
  if(Pattern.compile("\\bdzieleni\\w*\\s+przez\\s+(?:zero|0)\\b").matcher(t).find()&&Pattern.compile("\\b(?:ma|powinn\\w*)\\s+zwraca\\w*\\s+(?:zero|0)(?!\\d|[.,]\\d)(?:\\b|$)").matcher(t).find()&&!Pattern.compile("\\b(?:nie|nigdy)\\s+(?:ma|powinn\\w*)\\s+zwraca").matcher(t).find())return "zero_divisor";
  if(Pattern.compile("\\btekst\\w*\\s+[\\\"']?false[\\\"']?\\s+wlacz").matcher(t).find()&&Pattern.compile("\\btekst\\w*\\s+[\\\"']?true[\\\"']?\\s+ma\\s+.*wlacz").matcher(t).find())return "boolean";
  if(Pattern.compile("\\blicznik\\w*\\b").matcher(t).find()&&Pattern.compile("\\bdodaj\\w*\\b").matcher(t).find()&&Pattern.compile("\\bzmniejsza\\w*\\b").matcher(t).find()&&Pattern.compile("\\brosnac\\s+o\\s+jeden\\b").matcher(t).find()&&Pattern.compile("\\blimit\\w*\\b").matcher(t).find())return "counter";
  if(t.matches(".*\\b(?:kod|skrypt\\w*|gdscript|gr[ay])\\b.*")&&t.matches(".*\\b(?:zegar\\w*|godzin\\w*|dob\\w*)\\b.*")&&t.matches(".*\\b(?:polnoc\\w*|24)\\b.*")&&t.matches(".*\\b(?:wrac\\w*|zawij\\w*|zakres\\w*)\\b.*"))return "clock_wrap";
  if(t.matches(".*\\b(?:kod|skrypt\\w*|gdscript|gr[ay])\\b.*")&&t.matches(".*\\bkat\\w*\\b.*")&&t.matches(".*\\b360\\b.*")&&t.matches(".*\\b(?:zawij\\w*|wrac\\w*|zakres\\w*)\\b.*"))return "angle_wrap";
  return Pattern.compile("\\bpo (?:puszczeniu|zwolnieniu) (?:gazu|przycisku gazu)\\b.{0,100}\\b(?:dalej|nadal)\\b").matcher(t).find()?"coast":null;
 }
 static boolean eligible(String path,String kind){
  String p=path.toLowerCase(Locale.ROOT),n=p.substring(p.lastIndexOf('/')+1);
  if(n.startsWith("test_")||n.startsWith("test-"))return false;
  for(String part:p.split("/"))if(Arrays.asList("tests","test","spec","specs").contains(part))return false;
  return Arrays.asList("zero_divisor","linear_blend").contains(kind)?p.endsWith(".gd")||p.endsWith(".py"):p.endsWith(Arrays.asList("coast","clock_wrap","angle_wrap").contains(kind)?".gd":".py");
 }
 static boolean identifier(String s){return !Arrays.asList("False","None","True","and","as","assert","async","await","break","class","continue","def","del","elif","else","except","finally","for","from","global","if","import","in","is","lambda","nonlocal","not","or","pass","raise","return","try","while","with","yield").contains(s);}
 static Candidate candidate(String kind,String source){
  String[] rows=source.split("\\r?\\n",-1);
  if(rows.length>100)return null;
  if("coast".equals(kind)){
   CoastingCheck.Case c=CoastingCheck.detect("Po puszczeniu gazu auto dalej jedzie. Popraw.",source);
   if(c==null)return null;
   for(int j=0;j<rows.length;j++){
    String x=rows[j].trim();
    if(x.isEmpty()||x.startsWith("#"))continue;
    if((j<c.line-4||j>c.line+1)&&!x.equals("extends RefCounted"))return null;
   }
   Matcher m=Pattern.compile("\\*\\s*(\\d+(?:\\.\\d+)?)\\s*\\*\\s*"+c.dt+"\\s*,").matcher(rows[c.line-2]);
   if(!m.find())return null;double rate=Double.parseDouble(m.group(1));
   if(!Double.isFinite(rate)||rate<=0||rate>20)return null;
   return new Candidate(c.line,c.speed+" = move_toward("+c.speed+", 0.0, "+m.group(1)+" * "+c.dt+")","Po puszczeniu gazu prędkość pozostaje bez zmian.","Próbki zwalniania w obie strony i brak zmiany pozostałych wierszy. Użyłem istniejącego współczynnika przyspieszenia jako przykładowego tempa zwalniania.",kind,c);
  }
  if("linear_blend".equals(kind)){
   List<Integer> lines=new ArrayList<>();for(int j=0;j<rows.length;j++)if(!rows[j].trim().isEmpty()&&!rows[j].trim().startsWith("#"))lines.add(j);
   boolean gd=lines.size()==3&&rows[lines.get(0)].trim().equals("extends RefCounted");if(!gd&&lines.size()!=2)return null;int def=lines.get(gd?1:0),ret=lines.get(gd?2:1);
   String pattern=gd?"func ([A-Za-z_]\\w*)\\(\\s*([A-Za-z_]\\w*)\\s*:\\s*float\\s*,\\s*([A-Za-z_]\\w*)\\s*:\\s*float\\s*,\\s*([A-Za-z_]\\w*)\\s*:\\s*float\\s*\\)\\s*->\\s*float\\s*:":"def\\s+([A-Za-z_]\\w*)\\(\\s*([A-Za-z_]\\w*)\\s*,\\s*([A-Za-z_]\\w*)\\s*,\\s*([A-Za-z_]\\w*)\\s*\\)\\s*:";
   Matcher f=Pattern.compile(pattern).matcher(rows[def].trim());if(!f.matches())return null;
   String fn=f.group(1),a=f.group(2),b=f.group(3),w=f.group(4);if(new HashSet<>(Arrays.asList(fn,a,b,w)).size()!=4||!Pattern.compile("blend|lerp|interpol").matcher(fn.toLowerCase(Locale.ROOT)).find())return null;
   for(String x:Arrays.asList(fn,a,b,w))if(!identifier(x)||Arrays.asList("lerpf","float","func","self","true","false","null","var").contains(x))return null;
   if(!rows[ret].matches("[ \\t]+return.*")||!rows[ret].replaceAll("\\s+","").equals("return"+a+"+"+b+"*"+w))return null;
   String replacement=gd?"return lerpf("+a+", "+b+", "+w+")":"return "+a+" + ("+b+" - "+a+") * "+w;
   return new Candidate(ret,replacement,"Funkcja dodaje wartość docelową zamiast przechodzić do niej liniowo.","Przy wadze 0 pozostaje wartość bieżąca, przy 1 docelowa, przy 0,5 środek.",kind,null);
  }
  if("zero_divisor".equals(kind)){
   List<Integer> lines=new ArrayList<>();for(int j=0;j<rows.length;j++)if(!rows[j].trim().isEmpty()&&!rows[j].trim().startsWith("#"))lines.add(j);
   boolean gd=lines.size()==3&&rows[lines.get(0)].trim().equals("extends RefCounted");
   if(!gd&&lines.size()!=2)return null;int def=lines.get(gd?1:0),ret=lines.get(gd?2:1);
   String pattern=gd?"func ([A-Za-z_]\\w*)\\(\\s*([A-Za-z_]\\w*)\\s*:\\s*float\\s*,\\s*([A-Za-z_]\\w*)\\s*:\\s*float\\s*\\)\\s*->\\s*float\\s*:":"def\\s+([A-Za-z_]\\w*)\\(\\s*([A-Za-z_]\\w*)(?:\\s*:\\s*(?:int|float))?\\s*,\\s*([A-Za-z_]\\w*)(?:\\s*:\\s*(?:int|float))?\\s*\\)\\s*(?:->\\s*(?:int|float)\\s*)?:";
   Matcher f=Pattern.compile(pattern).matcher(rows[def].trim());if(!f.matches())return null;
   String fn=f.group(1),n=f.group(2),d=f.group(3);
   if(new HashSet<>(Arrays.asList(fn,n,d)).size()!=3||!Pattern.compile("div|ratio|rate|quotient|dziel|sredni").matcher(fn.toLowerCase(Locale.ROOT)).find())return null;
   for(String x:Arrays.asList(fn,n,d))if(!identifier(x)||Arrays.asList("float","func","self","true","false","null","var").contains(x))return null;
   if(!rows[ret].matches("[ \\t]+return.*")||!rows[ret].replaceAll("\\s+","").equals("return"+n+"/"+d))return null;
   return new Candidate(ret,"return "+(gd?"0.0":"0")+" if "+d+" == "+(gd?"0.0":"0")+" else "+n+" / "+d,"Funkcja dzieli bez sprawdzenia dzielnika.","Przykłady 8/2→4, 8/0→0, 8/−2→−4; normalne dzielenie zachowane.",kind,null);
  }
  if(Arrays.asList("clock_wrap","angle_wrap").contains(kind)){
   List<Integer> lines=new ArrayList<>();for(int j=0;j<rows.length;j++)if(!rows[j].trim().isEmpty()&&!rows[j].trim().startsWith("#"))lines.add(j);
   if(lines.size()!=3||!rows[lines.get(0)].trim().equals("extends RefCounted"))return null;
   boolean clock="clock_wrap".equals(kind);
   String pattern="func ([A-Za-z_]\\w*)\\(\\s*([A-Za-z_]\\w*)\\s*:\\s*float\\s*,\\s*([A-Za-z_]\\w*)\\s*:\\s*float";
   if(clock)pattern+="\\s*,\\s*([A-Za-z_]\\w*)\\s*:\\s*float";
   Matcher f=Pattern.compile(pattern+"\\s*\\)\\s*->\\s*float\\s*:").matcher(rows[lines.get(1)].trim());if(!f.matches())return null;
   Set<String> seen=new HashSet<>();for(int k=1;k<=f.groupCount();k++)if(!seen.add(f.group(k))||!identifier(f.group(k))||Arrays.asList("fposmod","float","func","self","true","false","null").contains(f.group(k)))return null;
   if(!Pattern.compile(clock?"clock|hour|time|godzin|zegar":"angle|kat|yaw").matcher((f.group(1)+" "+f.group(2)).toLowerCase(Locale.ROOT)).find())return null;
   String expr=f.group(2)+" + "+f.group(3)+(clock?" * "+f.group(4):"");int i=lines.get(2);
   if(!rows[i].matches("[ \\t]+return.*")||!rows[i].replaceAll("\\s+","").equals(("return "+expr).replaceAll("\\s+","")))return null;
   int limit=clock?24:360;return new Candidate(i,"return fposmod("+expr+", "+limit+".0)","Wartość rośnie bez zawijania do wskazanego zakresu.","Sprawdziłem arytmetyczne zawijanie do 0.."+limit+" (górna granica wyłączona), także wartości ujemne.",kind,null);
  }
  // Restrict to a single simple top-level function with exactly one return.
  List<Integer> lines=new ArrayList<>();
  for(int j=0;j<rows.length;j++)if(!rows[j].trim().isEmpty()&&!rows[j].trim().startsWith("#"))lines.add(j);
  if(lines.size()!=2)return null;int def=lines.get(0),ret=lines.get(1);
  if(!rows[ret].matches("[ \\t]+return\\s+.+"))return null;
  if("boolean".equals(kind)){
   Matcher f=Pattern.compile("def\\s+([A-Za-z_]\\w*)\\(\\s*([A-Za-z_]\\w*)\\s*\\)\\s*:\\s*").matcher(rows[def]);if(!f.matches())return null;
   String fn=f.group(1),v=f.group(2);if(!identifier(fn)||!identifier(v)||Arrays.asList("bool","str","isinstance").contains(fn)||Arrays.asList("bool","str","isinstance").contains(v))return null;
   if(!rows[ret].matches("[ \\t]+return\\s+bool\\(\\s*"+v+"\\s*\\)\\s*(?:#.*)?"))return null;
   return new Candidate(ret,"return False if isinstance("+v+", str) and "+v+" == \"false\" else bool("+v+")","bool('false') daje True, bo tekst nie jest pusty.","Dokładny tekst 'false' daje False, 'true' daje True; inne wcześniejsze przypadki nie są zmieniane.",kind,null);
  }
  if("counter".equals(kind)){
   Matcher f=Pattern.compile("def\\s+([A-Za-z_]\\w*)\\(\\s*([A-Za-z_]\\w*)\\s*,\\s*([A-Za-z_]\\w*)\\s*\\)\\s*:\\s*").matcher(rows[def]);if(!f.matches())return null;
   String fn=f.group(1),v=f.group(2),lim=f.group(3);if(!identifier(fn)||!identifier(v)||!identifier(lim)||fn.equals("min")||v.equals(lim)||v.equals("min")||lim.equals("min"))return null;
   if(!rows[ret].matches("[ \\t]+return\\s+min\\(\\s*"+v+"\\s*-\\s*1\\s*,\\s*"+lim+"\\s*\\)\\s*(?:#.*)?"))return null;
   return new Candidate(ret,"return min("+v+" + 1, "+lim+")","Funkcja odejmuje jeden zamiast dodawać.","Przykłady 0→1, 4→5 przy limicie 5 oraz 5→5.",kind,null);
  }
  return null;
 }
 static String apply(String source,Candidate c){
  String[] rows=source.split("(?<=\\n)",-1);String old=rows[c.line];
  String indent=old.substring(0,old.length()-old.replaceFirst("^[ \\t]*","").length());String end=old.endsWith("\r\n")?"\r\n":old.endsWith("\n")?"\n":"";
  rows[c.line]=indent+c.replacement+end;return String.join("",rows);
 }
 static boolean verify(String source,String next,Candidate c){
  if(!apply(source,c).equals(next))return false;
  if(c.coast!=null)return CoastingCheck.verify(source,next,c.coast);
  if("linear_blend".equals(c.kind))return blend(10,20,0)==10&&blend(10,20,1)==20&&blend(10,20,.5)==15&&blend(-4,8,.25)==-1;
  if("zero_divisor".equals(c.kind))return divide(8,2)==4&&divide(8,0)==0&&divide(8,-2)==-4&&divide(0,0)==0&&divide(1,.5)==2;
  if(Arrays.asList("clock_wrap","angle_wrap").contains(c.kind)){
   double lim="clock_wrap".equals(c.kind)?24:360;
   return wrap(lim,lim)==0&&wrap(lim+.25,lim)==.25&&wrap(-.25,lim)==lim-.25&&wrap(lim*3+1,lim)==1;
  }
  if("counter".equals(c.kind))return Math.min(0+1,5)==1&&Math.min(4+1,5)==5&&Math.min(5+1,5)==5;
  if("boolean".equals(c.kind))return !value("false")&&value("true")&&value("custom")&&!value("");
  return false;
 }
 static double blend(double a,double b,double w){return a+(b-a)*w;}
 static double divide(double n,double d){return d==0?0:n/d;}
 static double wrap(double x,double limit){return ((x%limit)+limit)%limit;}
 static boolean value(String s){return !"false".equals(s)&&!s.isEmpty();}
}
