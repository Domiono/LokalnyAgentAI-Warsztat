package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Exact first complete visible definition from a matching source title. No rewriting or inference. */
final class DefinitionEvidence {
 static String subject(String q){
  Matcher m=Pattern.compile("(?:co to(?: jest)?|czym jest|kim jest)\\s+([a-z0-9 -]{2,80})[ ?.]*").matcher(ResearchPolicy.fold(q));
  if(!m.matches())return null;String t=m.group(1).replaceFirst("^[ -]+","").replaceFirst("[ -]+$","");
  return !t.isEmpty()&&t.split("\\s+").length<=6?t:null;
 }
 static String sentence(String row){
  int level=0;
  for(int i=0;i<row.length();i++){
   char c=row.charAt(i);if(c=='(')level++;else if(c==')')level=Math.max(0,level-1);
   else if((c=='.'||c=='!'||c=='?')&&level==0&&(i+1==row.length()||Character.isWhitespace(row.charAt(i+1)))){
    String cut=row.substring(0,i+1).trim();
    if(c=='.'&&Pattern.compile("(?i)\\b(?:np|m\\.in|itp|tj|tzw|ok|ang|stgr|łac|r|dr)\\.$").matcher(cut).find())continue;
    return cut.length()>=45&&cut.length()<=260&&cut.split("\\s+").length>=7?cut:"";
   }
  }return "";
 }
 static String select(String question,String title,List<String> rows){
  String target=subject(question);if(target==null)return "";String t=ResearchPolicy.fold(title);
  String escaped=Pattern.quote(target);
  if(!t.equals(target)&&!Pattern.compile("^"+escaped+"\\s+[–—\\-|:]\\s+").matcher(t).find())return "";
  Pattern head=Pattern.compile("^"+escaped+"\\s*(?:\\([^)]{0,100}\\)\\s*)?(?:,\\s*[a-z0-9 ]{2,65}\\s*)?(?:\\[\\s*\\d{1,4}\\s*\\]\\s*)*(?:[–—-]\\s+|(?:to|jest|oznacza)\\s+)");
  for(int i=0;i<Math.min(300,rows.size());i++){String row=rows.get(i);if(row==null||!head.matcher(ResearchPolicy.fold(row)).find())continue;String ex=sentence(row);if(!ex.isEmpty())return ex;}
  return "";
 }
}
