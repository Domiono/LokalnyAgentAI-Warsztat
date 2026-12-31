package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class BranchGuard066{
 static final String NAME="[A-Za-z_][A-Za-z_0-9]{0,47}",OPERAND="(?:"+NAME+"|-?(?:0|[1-9][0-9]{0,11})(?:\\.[0-9]{1,9})?)";
 static final Pattern COND=Pattern.compile("([ \\t]+)if[ \\t]+("+OPERAND+")[ \\t]*(<=|>=|==|!=|<|>)[ \\t]*("+OPERAND+")[ \\t]*:"),RET=Pattern.compile("([ \\t]+)return[ \\t]+(.+)");
 static final List<String> OPS=Arrays.asList("<","<=",">",">=","==","!=");
 static String[] parse(List<String> rows){
  if(rows.size()!=4&&rows.size()!=5)return null;
  Matcher c=COND.matcher(rows.get(1)),yes=RET.matcher(rows.get(2)),no=RET.matcher(rows.get(rows.size()-1));
  if(!c.matches()||!yes.matches()||!no.matches())return null;
  String outer=c.group(1),inner=yes.group(1),indent=outer+inner+no.group(1);
  if(!inner.startsWith(outer)||inner.length()<=outer.length()||!indent.matches(" +|\\t+"))return null;
  if(rows.size()==4){if(!no.group(1).equals(outer))return null;}
  else if(!rows.get(3).equals(outer+"else:")||!no.group(1).equals(inner))return null;
  return new String[]{c.group(2),c.group(3),c.group(4),yes.group(2),no.group(2)};
 }
 static boolean compare(double a,String op,double b){
  switch(op){case "<":return a<b;case "<=":return a<=b;case ">":return a>b;case ">=":return a>=b;case "==":return a==b;case "!=":return a!=b;default:throw new IllegalArgumentException();}
 }
 static List<String> candidates(String source){
  String[] rows=source.split("(?<=\\n)",-1);int at=-1,start=0,end=0;String old=null;
  for(int i=0;i<rows.length;i++){Matcher m=COND.matcher(rows[i].replaceFirst("[\\r\\n]+$",""));if(m.matches()){if(at>=0)return Collections.emptyList();at=i;old=m.group(3);start=m.start(3);end=m.end(3);}}
  List<String> out=new ArrayList<>();if(at<0)return out;String line=rows[at];
  for(String op:OPS)if(!op.equals(old)){rows[at]=line.substring(0,start)+op+line.substring(end);out.add(String.join("",rows));}
  return out;
 }
 static boolean validTokens(List<String> tokens,Set<String> params,boolean gd){
  class Parser{
   int i=0;
   boolean take(String wanted){if(i<tokens.size()&&tokens.get(i).equals(wanted)){i++;return true;}return false;}
   boolean atom(int d){
    if(d>16||i>=tokens.size())return false;
    if(take("-"))return atom(d+1);
    if(take("("))return expr(d+1)&&take(")");
    String token=tokens.get(i++);if(params.contains(token))return true;
    if(Character.isDigit(token.charAt(0)))return token.length()==1||token.charAt(0)!='0'||token.charAt(1)=='.';
    int n=gd?(token.equals("maxi")?2:token.equals("clampf")?3:0):(token.equals("min")||token.equals("max")?2:0);
    if(n==0||!take("("))return false;
    for(int k=0;k<n;k++){if(k>0&&!take(","))return false;if(!expr(d+1))return false;}
    return take(")");
   }
   boolean product(int d){if(!atom(d))return false;while(take("*")||take("/"))if(!atom(d))return false;return true;}
   boolean expr(int d){if(!product(d))return false;while(take("+")||take("-"))if(!product(d))return false;return true;}
  }
  Parser parser=new Parser();return parser.expr(0)&&parser.i==tokens.size();
 }

}
