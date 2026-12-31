package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class PythonLexical063{
 static final String BAD="Nie potwierdziłem odczytu pliku Python.";
 static String request(String t){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz)\\s+(?:nawiasy\\s+i\\s+napisy|typowe\\s+błędy|typowe\\s+bledy)\\s+w\\s+pliku\\s+(?:Python\\s+)?([A-Za-z0-9_./-]{1,140}\\.py)[?!]?").matcher(t.trim());return m.matches()?m.group(1):null;}
 static class Result{String status,detail;int line;Result(String s,int l,String d){status=s;line=l;detail=d;}}
 static Result scan(String s){
  if(s==null||s.length()>80000||s.indexOf(0)>=0)return new Result("held",0,"zakres lub kodowanie");
  s=s.replace("\r\n","\n").replace("\r","\n");int lines=0;for(int j=0;j<s.length();j++)if(s.charAt(j)=='\n'&&++lines>5000)return new Result("held",0,"zakres lub kodowanie");
  ArrayDeque<int[]> stack=new ArrayDeque<>();int i=0,line=1,start=0;char quote=0;boolean triple=false;
  while(i<s.length()){
   char c=s.charAt(i);
   if(quote!=0){
    if(c=='\\'){if(i+1<s.length()){if(s.charAt(i+1)=='\n')line++;else if(s.charAt(i+1)=='\r'&&i+2<s.length()&&s.charAt(i+2)=='\n'){line++;i++;}}i+=2;continue;}
    if(triple&&i+2<s.length()&&c==quote&&s.charAt(i+1)==quote&&s.charAt(i+2)==quote){quote=0;i+=3;continue;}
    if(!triple&&c==quote){quote=0;i++;continue;}
    if((c=='\r'||c=='\n')&&!triple)return new Result("error",start,"niezamknięty napis");
    if(c=='\n')line++;i++;continue;
   }
   if(c=='#'){int next=s.indexOf('\n',i);if(next<0)break;i=next;continue;}
   if(c=='\''||c=='"'){
    int k=i;while(k>0&&Character.isLetter(s.charAt(k-1)))k--;String prefix=s.substring(k,i).toLowerCase(Locale.ROOT);
    if(Arrays.asList("f","fr","rf","t","tr","rt").contains(prefix))return new Result("held",line,"f-string lub t-string");
    quote=c;start=line;triple=i+2<s.length()&&s.charAt(i+1)==c&&s.charAt(i+2)==c;i+=triple?3:1;continue;
   }
   if("([{".indexOf(c)>=0){if(stack.size()>=256)return new Result("held",line,"limit zagnieżdżenia");stack.push(new int[]{c,line});}
   else if(")]}".indexOf(c)>=0){int want="([{".charAt(")]}".indexOf(c));if(stack.isEmpty()||stack.peek()[0]!=want)return new Result("error",line,"niedopasowany nawias "+c);stack.pop();}
   else if(c=='\\'){if(i+1<s.length()&&s.charAt(i+1)=='\n'){line++;i+=2;continue;}if(i+2<s.length()&&s.charAt(i+1)=='\r'&&s.charAt(i+2)=='\n'){line++;i+=3;continue;}return new Result("held",line,"nietypowa kontynuacja wiersza");}
   if(c=='\n')line++;i++;
  }
  if(quote!=0)return new Result("error",start,"niezamknięty napis");
  if(!stack.isEmpty())return new Result("error",stack.peek()[1],"niezamknięty nawias "+(char)stack.peek()[0]);
  return new Result("ok",0,"");
 }
 static String report(String s){
  Result r=scan(s);String out=r.status.equals("error")?"Rozpoznany błąd leksykalny Python: wiersz "+r.line+", "+r.detail+".":r.status.equals("held")?"Kontrola leksykalna Python niepełna: "+r.detail+(r.line>0?" (wiersz "+r.line+")":"")+".":"Kontrola leksykalna Python: nie wykryłem niedomkniętych nawiasów ani napisów.";
  return out+" To nie pełny parser Pythona; nie potwierdza poprawności składni, wcięć ani wykonania. Nie uruchomiłem kodu i nie zmieniłem pliku.";
 }
}
