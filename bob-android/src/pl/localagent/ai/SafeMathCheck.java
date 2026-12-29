package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;

// Bounded arithmetic on recognized literal Python return expressions. No eval or execution.
final class SafeMathCheck {
 static final String NUM="(-?\\d+(?:[.,]\\d+)?)";
 static final class Case{String name,parameter,original,replacement;double[] args;double actual,expected;int line;boolean grounding,cup;Case(String n,double[] a,double v,double x,int l){name=n;args=a;actual=v;expected=x;line=l;}}
 static final class Result{String name,parameter;double value;int line;Result(String n,double v,int l){name=n;value=v;line=l;}}
 static double finite(double n){if(!Double.isFinite(n)||Math.abs(n)>1e12)throw new IllegalArgumentException("bound");return n;}
 static boolean close(double a,double b){return Math.abs(a-b)<=1e-9*Math.max(1,Math.max(Math.abs(a),Math.abs(b)));}
 static double num(String x){return finite(Double.parseDouble(x.replace(',','.')));}
 static class Parser{
   String s;int pos;Map<String,Double> vars;Parser(String x,Map<String,Double> m){if(x.length()>300)throw new IllegalArgumentException();s=x;vars=m;}
   void ws(){while(pos<s.length()&&Character.isWhitespace(s.charAt(pos)))pos++;}
   boolean eat(char c){ws();if(pos<s.length()&&s.charAt(pos)==c){pos++;return true;}return false;}
   double expression(int d){if(d>20)throw new IllegalArgumentException();double x=term(d+1);while(true){if(eat('+'))x=finite(x+term(d+1));else if(eat('-'))x=finite(x-term(d+1));else return x;}}
   double term(int d){double x=factor(d+1);while(true){if(eat('*'))x=finite(x*factor(d+1));else if(eat('/'))x=finite(x/factor(d+1));else return x;}}
   double factor(int d){if(d>20)throw new IllegalArgumentException();if(eat('+'))return factor(d+1);if(eat('-'))return finite(-factor(d+1));if(eat('(')){double v=expression(d+1);if(!eat(')'))throw new IllegalArgumentException();return v;}
     ws();Matcher m=Pattern.compile("[A-Za-z_]\\w*|(?:\\d+\\.?\\d*|\\.\\d+)").matcher(s);m.region(pos,s.length());if(!m.lookingAt())throw new IllegalArgumentException();String t=m.group();pos=m.end();if(vars.containsKey(t))return vars.get(t);return finite(Double.parseDouble(t));}
   double run(){double x=expression(0);ws();if(pos!=s.length())throw new IllegalArgumentException();return x;}
 }
 static List<Result> pure(String source,double[] args){
    List<Result> out=new ArrayList<>();String[] lines=source.split("\\r?\\n",-1);
    Pattern def=Pattern.compile("def ([A-Za-z_]\\w*)\\(([^()]*)\\):\\s*"),ret=Pattern.compile("[ \\t]+return\\s+(.+?)\\s*");
    for(int i=0;i<lines.length;i++){Matcher m=def.matcher(lines[i]);if(!m.matches())continue;
      int j=i+1;while(j<lines.length&&lines[j].trim().isEmpty())j++;if(j>=lines.length)continue;
      Matcher ex=ret.matcher(lines[j]);if(!ex.matches())continue;
      // Reject any additional statement in the same function body.
      boolean extra=false;for(int k=j+1;k<lines.length;k++){if(lines[k].trim().isEmpty())continue;if(Character.isWhitespace(lines[k].charAt(0))){extra=true;break;}break;}if(extra)continue;
      // No decorators, defaults, annotations, varargs or calls.
      if(i>0&&lines[i-1].trim().startsWith("@"))continue;
      String[] params=m.group(2).trim().isEmpty()?new String[0]:m.group(2).split(",");if(params.length!=args.length)continue;Map<String,Double> vars=new HashMap<>();boolean bad=false;
      for(int k=0;k<params.length;k++){String p=params[k].trim();if(!p.matches("[A-Za-z_]\\w*")||vars.containsKey(p)){bad=true;break;}vars.put(p,args[k]);}if(bad)continue;
      try{double v=new Parser(ex.group(1),vars).run();out.add(new Result(m.group(1),v,j+1));}catch(Exception ignored){}
    }return out;
 }
 static Case explicit(String text,String source){
    String t=ChatProtocol.folded(text);double[] args;double actual,expected;
    Matcher m=Pattern.compile("(?:dodaj\\w*|odejm\\w*|mnoz\\w*|dziele|licze)\\s+"+NUM+"\\s+(?:i|oraz|od|przez|razy)\\s+"+NUM+"[^.?!]{0,80}?(?:pokazuje|zwraca|wychodzi|wynosi)\\s+"+NUM+"\\s+zamiast\\s+"+NUM).matcher(t);
    try{if(m.find()){args=new double[]{num(m.group(1)),num(m.group(2))};actual=num(m.group(3));expected=num(m.group(4));}
    else{m=Pattern.compile("rabat\\s+(dziesiec|\\d+(?:[.,]\\d+)?)\\s*(?:%|procent)[\\s\\S]{0,120}?(?:zaplacic|wynosic)\\s+"+NUM+"\\s+zamiast\\s+"+NUM+"\\s+przy cenie\\s+"+NUM).matcher(t);
      if(!m.find())return null;args=new double[]{num(m.group(4)),("dziesiec".equals(m.group(1))?10:num(m.group(1)))/100};actual=num(m.group(3));expected=num(m.group(2));}
    if(close(actual,expected))return null;
    List<Result> found=new ArrayList<>();for(Result r:pure(source,args))if(close(r.value,actual))found.add(r);if(found.size()!=1)return null;Result r=found.get(0);return new Case(r.name,args,r.value,expected,r.line);
    }catch(Exception e){return null;}
 }
 static List<Result> gdPure(String source,double arg){
    List<Result> out=new ArrayList<>();String[] lines=source.split("\\r?\\n",-1);
    Pattern def=Pattern.compile("func\\s+([A-Za-z_]\\w*)\\(\\s*([A-Za-z_]\\w*)(?:\\s*:\\s*(?:float|int))?\\s*\\)(?:\\s*->\\s*(?:float|int))?\\s*:\\s*"),ret=Pattern.compile("[ \\t]+return\\s+(.+?)\\s*");
    for(int i=0;i<lines.length;i++){Matcher m=def.matcher(lines[i]);if(!m.matches()||!m.group(1).toLowerCase(Locale.ROOT).matches(".*(ground|foot|sole|contact).*")||!m.group(2).toLowerCase(Locale.ROOT).matches(".*(ground|floor|terrain).*"))continue;
      int j=i+1;while(j<lines.length&&lines[j].trim().isEmpty())j++;if(j>=lines.length)continue;Matcher e=ret.matcher(lines[j]);if(!e.matches())continue;
      boolean extra=false;for(int k=j+1;k<lines.length;k++){if(lines[k].trim().isEmpty())continue;if(Character.isWhitespace(lines[k].charAt(0)))extra=true;break;}if(extra)continue;
      try{Map<String,Double> vars=new HashMap<>();vars.put(m.group(2),arg);double v=new Parser(e.group(1),vars).run();Result r=new Result(m.group(1),v,j+1);r.parameter=m.group(2);out.add(r);}catch(Exception ignored){}
    }return out;
 }
 static Case grounding(String task,String source){
    String t=ChatProtocol.folded(task);
    if(!ChatProtocol.has(t,"\\b(stopy|stopa|piety|pieta)\\b")||!ChatProtocol.has(t,"\\b(podloza|ziemi|podlozu|grunt\\w*)\\b")||!ChatProtocol.has(t,"\\b(wisi|wisza|wisiec|powietrzu|nad ziemia|nie dotykaja|nie dotykac)\\b"))return null;
    List<Case> found=new ArrayList<>();for(Result a:gdPure(source,0)){List<Result> other=new ArrayList<>();for(Result b:gdPure(source,2.5))if(b.name.equals(a.name))other.add(b);if(other.size()==1&&a.value>0.005&&a.value<=.5&&other.get(0).value-2.5>.005&&other.get(0).value-2.5<=.5){Case c=new Case(a.name,new double[]{0},a.value,0,a.line);c.grounding=true;c.parameter=a.parameter;found.add(c);}}
    return found.size()==1?found.get(0):null;
 }
 static Case cup(String task,String source){
    String t=ChatProtocol.folded(task);if(!ChatProtocol.has(t,"\\b(kubek|kubka|kubki|kubkiem)\\b")||!ChatProtocol.has(t,"\\b(ida|idzie|chod\\w*|walk\\w*)\\b")||!ChatProtocol.has(t,"pionow\\w*")||!ChatProtocol.has(t,"skos\\w*|przechyl\\w*|pochyl\\w*"))return null;
    String[] lines=source.split("\\r?\\n",-1);
    Pattern def=Pattern.compile("func\\s+([A-Za-z_]\\w*)\\(\\s*([A-Za-z_]\\w*)\\s*:\\s*String\\s*\\)\\s*->\\s*float\\s*:\\s*"),ret=Pattern.compile("([ \\t]+)return\\s+(-?\\d+(?:\\.\\d+)?)\\s*");List<Case> found=new ArrayList<>();
    for(int i=0;i<lines.length;i++){Matcher f=def.matcher(lines[i]);if(!f.matches()||!f.group(1).toLowerCase(Locale.ROOT).matches(".*(cup|mug).*")||!f.group(1).toLowerCase(Locale.ROOT).matches(".*(angle|tilt|rotation).*"))continue;
        Pattern cond=Pattern.compile("([ \\t]+)if\\s+"+Pattern.quote(f.group(2))+"\\s*==\\s*[\"'](?:walking|walk)[\"']\\s*:\\s*");
        for(int j=i+1;j+1<lines.length;j++){if(!lines[j].trim().isEmpty()&&!Character.isWhitespace(lines[j].charAt(0)))break;Matcher c=cond.matcher(lines[j]);if(!c.matches())continue;Matcher r=ret.matcher(lines[j+1]);if(!r.matches()||r.group(1).length()<=c.group(1).length())continue;double v=num(r.group(2));if(Math.abs(v)<=.1||Math.abs(v)>180)continue;
           boolean extra=false;for(int k=j+2;k<lines.length;k++){if(lines[k].trim().isEmpty())continue;if(lines[k].length()-lines[k].replaceFirst("^[ \\t]*","").length()>c.group(1).length())extra=true;break;}if(extra)continue;
           Case row=new Case(f.group(1),new double[0],v,0,j+2);row.cup=true;row.original=source;row.replacement="return 0.0";found.add(row);
        }
    }return found.size()==1?found.get(0):null;
 }
 static boolean verify(String next,Case test){if(test.cup){String[] a=test.original.split("\\r?\\n",-1),b=next.split("\\r?\\n",-1);if(a.length!=b.length)return false;for(int i=0;i<a.length;i++){if(i==test.line-1){if(!b[i].trim().equals(test.replacement))return false;}else if(!a[i].equals(b[i]))return false;}return true;}if(test.grounding){for(double ground:new double[]{0,2.5}){int n=0;boolean ok=false;for(Result r:gdPure(next,ground))if(r.name.equals(test.name)){n++;ok=close(r.value,ground);}if(n!=1||!ok)return false;}return true;}int found=0;boolean ok=false;for(Result r:pure(next,test.args))if(r.name.equals(test.name)){found++;ok=close(r.value,test.expected);}return found==1&&ok;}
}
