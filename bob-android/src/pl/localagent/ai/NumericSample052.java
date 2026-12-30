package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class NumericSample052{
 static final String NUM="-?\\d+(?:[.,]\\d+)?";
 static final class Request{String fn,path;double[] args;double want;Request(String f,String p,double[] a,double w){fn=f;path=p;args=a;want=w;}}
 static Request request(String text){
  Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|przetestuj)\\s+funkcj(?:ę|e)\\s+([A-Za-z_]\\w*)\\s+w\\s+pliku\\s+([^\\r\\n]+?\\.(?:py|gd))\\s+dla\\s+("+NUM+"(?:\\s*;\\s*"+NUM+"){0,3})\\s+(?:oczekuję|oczekuje|oczekiwany wynik)\\s+("+NUM+")[.!?]?").matcher(text.trim());
  if(!m.matches())return null;
  try{String[] values=m.group(3).split(";");double[] a=new double[values.length];for(int i=0;i<a.length;i++){a[i]=SafeMathCheck.num(values[i].trim());if(Math.abs(a[i])>1e9)return null;}double want=SafeMathCheck.num(m.group(4));if(Math.abs(want)>1e9)return null;return new Request(m.group(1),m.group(2).trim(),a,want);}catch(Exception e){return null;}
 }
 static List<SafeMathCheck.Result> gd(String source,double[] args,String name){
  List<SafeMathCheck.Result> out=new ArrayList<>();String[] lines=source.split("\\r?\\n",-1);
  Pattern def=Pattern.compile("func\\s+"+Pattern.quote(name)+"\\(\\s*([A-Za-z_]\\w*\\s*:\\s*float(?:\\s*,\\s*[A-Za-z_]\\w*\\s*:\\s*float)*)\\s*\\)\\s*->\\s*float\\s*:\\s*"),ret=Pattern.compile("[ \\t]+return\\s+(.+?)\\s*");
  for(int i=0;i<lines.length;i++){
   Matcher m=def.matcher(lines[i]);if(!m.matches())continue;String[] pp=m.group(1).split(",");if(pp.length!=args.length)continue;
   Map<String,Double> vars=new HashMap<>();boolean bad=false;for(int k=0;k<pp.length;k++){String p=pp[k].split(":")[0].trim();if(vars.put(p,args[k])!=null)bad=true;}if(bad)continue;
   int j=i+1;while(j<lines.length&&lines[j].trim().isEmpty())j++;if(j>=lines.length)continue;Matcher e=ret.matcher(lines[j]);if(!e.matches())continue;
   boolean extra=false;for(int k=j+1;k<lines.length;k++){if(lines[k].trim().isEmpty())continue;if(Character.isWhitespace(lines[k].charAt(0)))extra=true;break;}if(extra)continue;
   // Conservative: float parameters and decimal literals only; integer division semantics are not emulated.
   Matcher tok=Pattern.compile("[A-Za-z_]\\w*|\\d+(?:\\.\\d+)?").matcher(e.group(1));boolean integer=false;while(tok.find())if(tok.group().matches("\\d+"))integer=true;if(integer)continue;
   try{double result=new SafeMathCheck.Parser(e.group(1),vars).run();out.add(new SafeMathCheck.Result(name,result,j+1));}catch(Exception ignored){}
  }return out;
 }
 static Double evaluate(String source,Request r){
  List<SafeMathCheck.Result> found=new ArrayList<>();
  for(SafeMathCheck.Result row:r.path.toLowerCase(Locale.ROOT).endsWith(".py")?SafeMathCheck.pure(source,r.args):gd(source,r.args,r.fn))if(r.fn.equals(row.name))found.add(row);
  return found.size()==1?found.get(0).value:null;
 }
 static String run(String source,Request r){
  String intro=r.path+": "+r.fn+" dla "+Arrays.toString(r.args)+". ";Double value=evaluate(source,r);
  if(value==null)return intro+"Nie mogę bezpiecznie obliczyć tej funkcji: obsługuję wyłącznie prosty, jednoznaczny return z arytmetyką.";
  return intro+String.format(Locale.ROOT,"Obliczony wynik %.9g, oczekiwany %.9g. ",value,r.want)+(SafeMathCheck.close(value,r.want)?"Przykład zgodny.":"Przykład niezgodny.")+" Nie uruchomiłem kodu projektu ani nie zapisałem zmian.";
 }
}
