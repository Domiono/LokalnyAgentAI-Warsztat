package pl.localagent.ai;
import java.text.Normalizer;
import java.util.*;
/** Exact contiguous user-quoted phrase, with original letters preserved. */
final class ResearchLiteralPhrase069 {
 static final String OPEN="\"„“«",CLOSE="\"””»",MARKS=OPEN+CLOSE;
 static final class Span{final int start,end;final String value;Span(int a,int b,String v){start=a;end=b;value=v;}}
 static boolean requested(String s){if(s==null)return false;for(int i=0;i<s.length();i++)if(MARKS.indexOf(s.charAt(i))>=0)return true;return false;}
 static List<Span> spans(String text){
  if(text==null)return null;List<Span> out=new ArrayList<>();int start=-1;char closer=0;
  for(int i=0;i<text.length();i++){char c=text.charAt(i);
   if(start<0){int at=OPEN.indexOf(c);if(at>=0){start=i;closer=CLOSE.charAt(at);}else if(MARKS.indexOf(c)>=0)return null;}
   else if(c==closer){
    String value=PublicResearch.normalizeQuote067(text.substring(start+1,i));if(value.length()<2||value.length()>120||value.codePoints().noneMatch(Character::isLetterOrDigit)||value.chars().anyMatch(x->x<32||"|<>\\".indexOf(x)>=0))return null;
    out.add(new Span(start,i+1,value));start=-1;if(out.size()>3)return null;
   }else if(MARKS.indexOf(c)>=0)return null;
  }return start<0?out:null;
 }
 static String restore(String query,String original){
  if(!requested(query))return requested(original)?null:query;List<Span> t=spans(query),r=spans(original);
  if(t==null||r==null||t.size()!=r.size())return null;
  for(int i=0;i<t.size();i++)if(!ResearchPolicy.fold(t.get(i).value).equals(ResearchPolicy.fold(r.get(i).value)))return null;
  StringBuilder b=new StringBuilder(query);for(int i=t.size()-1;i>=0;i--)b.replace(t.get(i).start,t.get(i).end,"\""+r.get(i).value+"\"");return b.toString();
 }
 static String normalize(String s){return Normalizer.normalize(PublicResearch.normalizeQuote067(s),Normalizer.Form.NFC).toLowerCase(Locale.ROOT);}
 static List<String> constraints(String q){List<Span> s=spans(q);if(s==null)return null;List<String> out=new ArrayList<>();for(Span p:s)out.add(normalize(p.value));return out;}
 static boolean boundary(int c){return Character.isLetterOrDigit(c)||c=='_';}
 static boolean permits(String text,List<String> phrases){
  if(phrases==null)return false;if(phrases.isEmpty())return true;String value=normalize(text);
  for(String p:phrases){
   boolean found=false;int at=0;
   while((at=value.indexOf(p,at))>=0){int end=at+p.length();
    if((!boundary(p.codePointAt(0))||at==0||!boundary(value.codePointBefore(at)))&&(!boundary(p.codePointBefore(p.length()))||end==value.length()||!boundary(value.codePointAt(end)))){found=true;break;}
    at++;
   }
   if(!found)return false;
  }return true;
 }
}
