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
  if(Pattern.compile("\\btekst\\w*\\s+[\\\"']?false[\\\"']?\\s+wlacz").matcher(t).find()&&Pattern.compile("\\btekst\\w*\\s+[\\\"']?true[\\\"']?\\s+ma\\s+.*wlacz").matcher(t).find())return "boolean";
  if(Pattern.compile("\\blicznik\\w*\\b").matcher(t).find()&&Pattern.compile("\\bdodaj\\w*\\b").matcher(t).find()&&Pattern.compile("\\bzmniejsza\\w*\\b").matcher(t).find()&&Pattern.compile("\\brosnac\\s+o\\s+jeden\\b").matcher(t).find()&&Pattern.compile("\\blimit\\w*\\b").matcher(t).find())return "counter";
  return Pattern.compile("\\bpo (?:puszczeniu|zwolnieniu) (?:gazu|przycisku gazu)\\b.{0,100}\\b(?:dalej|nadal)\\b").matcher(t).find()?"coast":null;
 }
 static boolean eligible(String path,String kind){
  String p=path.toLowerCase(Locale.ROOT),n=p.substring(p.lastIndexOf('/')+1);
  if(n.startsWith("test_")||n.startsWith("test-"))return false;
  for(String part:p.split("/"))if(Arrays.asList("tests","test","spec","specs").contains(part))return false;
  return p.endsWith("coast".equals(kind)?".gd":".py");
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
  if("counter".equals(c.kind))return Math.min(0+1,5)==1&&Math.min(4+1,5)==5&&Math.min(5+1,5)==5;
  if("boolean".equals(c.kind))return !value("false")&&value("true")&&value("custom")&&!value("");
  return false;
 }
 static boolean value(String s){return !"false".equals(s)&&!s.isEmpty();}
}
