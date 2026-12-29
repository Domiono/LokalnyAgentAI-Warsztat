package pl.localagent.ai;
import java.text.Normalizer;
import java.util.*;
import java.util.regex.*;
/** Bounded pure coast branch validation; never executes project code. */
final class CoastingCheck {
 static final class Case {
  final int line; final String speed,dt;
  Case(int i,String v,String d){line=i;speed=v;dt=d;}
 }
 static Case detect(String task,String source){
  String t=Normalizer.normalize(task.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","");
  if(!Pattern.compile("\\bpo (?:puszczeniu|zwolnieniu) (?:gazu|przycisku gazu)\\b.{0,100}\\b(?:dalej|nadal)\\b").matcher(t).find())return null;
  String[] rows=source.split("\\r?\\n",-1);List<Case> found=new ArrayList<>();
  Pattern def=Pattern.compile("func\\s+\\w+\\(\\s*(speed|velocity)\\s*:\\s*float\\s*,\\s*(throttle|accelerator)\\s*:\\s*float\\s*,\\s*(delta|dt)\\s*:\\s*float\\s*\\)\\s*->\\s*float\\s*:");
  for(int i=0;i+5<rows.length;i++){
   Matcher m=def.matcher(rows[i]);if(!m.matches())continue;
   String v=m.group(1),th=m.group(2),dt=m.group(3);
   if(!rows[i+1].matches("[ \\t]+if\\s+"+th+"\\s*!=\\s*0(?:\\.0)?\\s*:"))continue;
   if(!rows[i+2].matches("[ \\t]+"+v+"\\s*=\\s*clampf\\(\\s*"+v+"\\s*\\+\\s*"+th+"\\s*\\*\\s*(?:\\d+(?:\\.\\d+)?)\\s*\\*\\s*"+dt+"\\s*,\\s*-\\d+(?:\\.\\d+)?\\s*,\\s*\\d+(?:\\.\\d+)?\\s*\\)"))continue;
   if(!rows[i+3].matches("[ \\t]+else\\s*:")||!rows[i+4].matches("[ \\t]+"+v+"\\s*=\\s*"+v+"\\s*(?:#.*)?")||!rows[i+5].matches("[ \\t]+return\\s+"+v+"\\s*"))continue;
   found.add(new Case(i+4,v,dt));
  }
  return found.size()==1?found.get(0):null;
 }
 static String guidance(Case c){return "Zmien tylko wiersz pozostawiajacy predkosc bez zmian. Po zwolnieniu gazu predkosc ma zblizac sie do zera od obu stron, a nie tylko byc ograniczona do przedzialu. Uzyj "+c.speed+" = move_toward("+c.speed+", 0.0, dodatnia_stala * "+c.dt+") z dodatnia liczbowa stala (np. 5.0). Zachowaj przyspieszenie i cofanie. Nie zmieniaj innych wierszy.";}
 static String preserveFinalNewline(String before,String after){
  if(before.endsWith("\r\n")&&!after.endsWith("\n"))return after+"\r\n";
  if(before.endsWith("\n")&&!after.endsWith("\n"))return after+"\n";
  if(!before.endsWith("\n")&&after.endsWith("\r\n"))return after.substring(0,after.length()-2);
  if(!before.endsWith("\n")&&after.endsWith("\n"))return after.substring(0,after.length()-1);
  return after;
 }
 static double step(double v,double rate,double t){return Math.copySign(Math.max(0,Math.abs(v)-rate*t),v);}
 static boolean verify(String before,String after,Case c){
  String[] a=before.split("\\r?\\n",-1),b=after.split("\\r?\\n",-1);
  if(a.length!=b.length)return false;
  for(int i=0;i<a.length;i++)if(i!=c.line&&!a[i].equals(b[i]))return false;
  Matcher m=Pattern.compile("[ \\t]+"+c.speed+"\\s*=\\s*move_toward\\(\\s*"+c.speed+"\\s*,\\s*0(?:\\.0)?\\s*,\\s*(\\d+(?:\\.\\d+)?)\\s*\\*\\s*"+c.dt+"\\s*\\)\\s*(?:#.*)?").matcher(b[c.line]);
  if(!m.matches())return false;
  double rate=Double.parseDouble(m.group(1));if(!Double.isFinite(rate)||rate<=0||rate>20)return false;
  for(double v:new double[]{10,-10})if(Math.abs(step(v,rate,.1))>=Math.abs(v)||step(v,rate,.1)*v<0)return false;
  return step(0,rate,1)==0;
 }
}
