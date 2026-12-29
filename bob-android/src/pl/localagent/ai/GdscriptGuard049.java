package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Narrow source-only guard for one simple typed GDScript function. Not a complete parser. */
final class GdscriptGuard049{
 static final String GUIDANCE="GDScript 4: nowe zmienne lokalne deklaruj var. Operator % działa na liczbach całkowitych; dla zmiennoprzecinkowego zawijania użyj fposmod lub wrapf. Użyj clampf dla float. Zachowaj typy i nazwy.";
 private static boolean containsFloat(String expr, Set<String> names){for(String n:names)if(Pattern.compile("\\b"+Pattern.quote(n)+"\\b").matcher(expr).find())return true;return false;}
 private static boolean cast(String expr){return Pattern.compile("\\b(?:int|floori|ceili|roundi)\\s*\\(").matcher(expr).find();}
 private static boolean arithmetic(String expr){return expr.matches("[A-Za-z0-9_+*/.() \\t-]+")&&!Pattern.compile("\\b[A-Za-z_]\\w*\\s*\\(").matcher(expr).find();}
 private static boolean floatMod(String expr,Set<String> names){
  if(cast(expr))return false;
  for(String n:names){String q=Pattern.quote(n);if(Pattern.compile("\\b"+q+"\\b\\s*%|%\\s*\\b"+q+"\\b").matcher(expr).find())return true;}
  Matcher m=Pattern.compile("\\(([^()]*)\\)\\s*%|%\\s*\\(([^()]*)\\)").matcher(expr);
  while(m.find()){String part=m.group(1)!=null?m.group(1):m.group(2);if(arithmetic(part)&&containsFloat(part,names))return true;}
  return false;
 }
 static String issue(String source){
  if(source.length()>8000)return null;List<String> rows=new ArrayList<>();for(String r:source.split("\\r?\\n"))if(!r.trim().isEmpty()&&!r.trim().startsWith("#"))rows.add(r);
  if(rows.size()<3||rows.size()>20||!rows.get(0).trim().equals("extends RefCounted"))return null;
  Matcher f=Pattern.compile("func\\s+[A-Za-z_]\\w*\\(([^()]*)\\)\\s*->\\s*(?:float|int|bool)\\s*:").matcher(rows.get(1));if(!f.matches())return null;
  Set<String> declared=new HashSet<>(),floats=new HashSet<>();
  for(String p:f.group(1).split(",")){Matcher a=Pattern.compile("\\s*([A-Za-z_]\\w*)\\s*:\\s*(float|int|bool)\\s*").matcher(p);if(!a.matches())return null;declared.add(a.group(1));if("float".equals(a.group(2)))floats.add(a.group(1));}
  for(int i=2;i<rows.size();i++){
   String r=rows.get(i);if(!(r.startsWith(" ")||r.startsWith("\t"))||r.contains("\"")||r.contains("'")||r.contains("#"))return null;
   String line=r.trim().replaceFirst(";$","");if(line.matches("^(?:if |else:|elif |for |while |match |return$).*"))return null;
   Matcher m=Pattern.compile("var\\s+([A-Za-z_]\\w*)\\s*(?::\\s*(float|int|bool))?\\s*(?::=|=)\\s*(.+)").matcher(line);
   Matcher a=Pattern.compile("([A-Za-z_]\\w*)\\s*=\\s*(.+)").matcher(line);String expr;
   if(m.matches()){declared.add(m.group(1));expr=m.group(3);if("float".equals(m.group(2))||(m.group(2)==null&&arithmetic(expr)&&containsFloat(expr,floats)))floats.add(m.group(1));}
   else if(a.matches()){if(!declared.contains(a.group(1)))return "Nowa zmienna lokalna "+a.group(1)+" wymaga deklaracji var.";expr=a.group(2);}
   else if(line.startsWith("return "))expr=line.substring(7);else return null;
   if(floatMod(expr,floats))return "Operator % ma operand float. Do zawijania zmiennoprzecinkowego użyj fposmod lub wrapf.";
  }
  return null;
 }
}
