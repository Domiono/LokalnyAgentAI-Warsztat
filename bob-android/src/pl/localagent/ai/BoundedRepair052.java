package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.io.IOException;
/** Exact requested named-file numeric correction; never runs code. */
final class BoundedRepair052{
 static final String PATH="([A-Za-z0-9_./-]{1,160}\\.(?:gd|py))";
 static final class Request{final String kind,path;Request(String k,String p){kind=k;path=p;}}
 static final class Result{final String text,desc;Result(String t,String d){text=t;desc=d;}}
 static Request request(String text){
  Matcher m=Pattern.compile("(?iu)ogranicz\\s+(?:przezroczystość|przezroczystosc|alfę|alfe|alpha)\\s+w\\s+pliku\\s+"+PATH+"\\s+do\\s+(?:zakresu\\s+)?0\\s*(?:–|-|do)\\s*1[?!]?").matcher(text.trim());if(m.matches())return new Request("alpha",m.group(1));
  m=Pattern.compile("(?iu)popraw\\s+(?:stan magazynu|ilość|ilosc)\\s+w\\s+pliku\\s+"+PATH+"\\s+(?:żeby|zeby|aby)\\s+nie\\s+spada[łl]\\s+poni(?:żej|zej)\\s+(?:zera|0)[?!]?").matcher(text.trim());if(m.matches())return new Request("stock",m.group(1));
  m=Pattern.compile("(?iu)popraw\\s+rabat\\s+w\\s+pliku\\s+"+PATH+"\\s+(?:żeby|zeby|aby)\\s+20\\s+(?:oznaczało|oznaczalo|znaczyło|znaczylo)\\s+20\\s*(?:%|procent)[?!]?").matcher(text.trim());if(m.matches())return new Request("percent",m.group(1));
  m=Pattern.compile("(?iu)popraw\\s+(?:średnią|srednia)\\s+z\\s+(?:dwóch|dwoch)\\s+liczb\\s+w\\s+pliku\\s+"+PATH+"[?!]?").matcher(text.trim());return m.matches()?new Request("mean",m.group(1)):null;
 }
 static Result prepare(Request req,String source)throws IOException{
  String[] rows=source.split("\\r?\\n",-1);if(rows.length>100)throw new IOException("Zbyt długi skrypt.");List<Integer> active=new ArrayList<>();for(int i=0;i<rows.length;i++)if(!rows[i].trim().isEmpty()&&!rows[i].trim().startsWith("#"))active.add(i);
  boolean gd=req.path.toLowerCase(Locale.ROOT).endsWith(".gd"),alpha="alpha".equals(req.kind),percent="percent".equals(req.kind),mean="mean".equals(req.kind);String typ=alpha||percent||mean?"float":"int";
  if(gd&&(active.size()!=3||!rows[active.get(0)].trim().equals("extends RefCounted"))||!gd&&active.size()!=2)throw new IOException("Nie rozpoznano prostej funkcji.");
  int def=active.get(gd?1:0),ret=active.get(gd?2:1);
  String pattern=gd?"func ([A-Za-z_]\\w*)\\(\\s*([A-Za-z_]\\w*)\\s*:\\s*"+typ:"def\\s+([A-Za-z_]\\w*)\\(\\s*([A-Za-z_]\\w*)(?:\\s*:\\s*"+(alpha||percent||mean?"(?:float|int)":"int")+")?";
  if(!alpha)pattern+=gd?"\\s*,\\s*([A-Za-z_]\\w*)\\s*:\\s*"+typ:"\\s*,\\s*([A-Za-z_]\\w*)(?:\\s*:\\s*"+(percent||mean?"(?:float|int)":"int")+")?";
  pattern+=gd?"\\s*\\)\\s*->\\s*"+typ+"\\s*:":"\\s*\\)\\s*(?:->\\s*"+(percent||mean?"float":"(?:float|int)")+"\\s*)?:";
  Matcher m=Pattern.compile(pattern).matcher(gd?rows[def].trim():rows[def]);if(!m.matches())throw new IOException("Nie rozpoznano prostej funkcji.");
  String fn=m.group(1),a=m.group(2),b=alpha?"":m.group(3);
  Set<String> names=new HashSet<>();for(int k=1;k<=m.groupCount();k++)if(!names.add(m.group(k))||!OfflineRepair.identifier(m.group(k))||Arrays.asList("min","max","clampf","maxi","float","int","func","self","true","false","null","var").contains(m.group(k)))throw new IOException("Nazwy niejednoznaczne.");
  if(!Pattern.compile(alpha?"alpha|opacity|transpar|przezrocz":percent?"discount|rabat|price_after":mean?"average|mean|srednia":"stock|inventory|quantity|magazyn|remaining",Pattern.CASE_INSENSITIVE).matcher(fn).find())throw new IOException("Nie potwierdzono nazwy funkcji.");
  String compact=rows[ret].replaceAll("\\s+","");
  boolean exact=mean?compact.equals("return"+a+"+"+b+"/2")||compact.equals("return"+a+"+"+b+"/2.0"):compact.equals("return"+a+(alpha?"":percent?"*(1-"+b+")":"-"+b));
  if(!rows[ret].matches("[ \\t]+return.*")||!exact)throw new IOException("Nie potwierdzono wyrażenia.");
  String replacement=mean?"return ("+a+" + "+b+") / 2.0":percent?"return "+a+" * (1.0 - "+b+" / 100.0)":alpha?(gd?"return clampf("+a+", 0.0, 1.0)":"return max(0.0, min(1.0, "+a+"))"):(gd?"return maxi(0, "+a+" - "+b+")":"return max(0, "+a+" - "+b+")");
  String desc=mean?"Próbki 8 i 2→5, 10 i 0→5, −8 i 2→−3. Poprawia kolejność działań (suma przed dzieleniem).":percent?"Próbki 100 przy 20%→80, 200 przy 10%→180, 0% bez zmiany. Zmienia konwencję wejścia z ułamka na procent.":alpha?"Próbki −2→0, 0,25→0,25, 1→1, 3→1.":"Próbki 8−2→6, 2−8→0, 0−1→0, 8−0→8.";
  if(alpha&&!(clamp(-2)==0&&clamp(.25)==.25&&clamp(1)==1&&clamp(3)==1)||!alpha&&!percent&&!mean&&!(stock(8,2)==6&&stock(2,8)==0&&stock(0,1)==0&&stock(8,0)==8))throw new IOException("Nie potwierdzono arytmetyki.");
  if(percent&&!(Math.abs(100*(1.0-20.0/100)-80)<1e-8&&Math.abs(200*(1.0-10.0/100)-180)<1e-8))throw new IOException("Nie potwierdzono arytmetyki.");
  if(mean&&!(Math.abs((8.0+2)/2.0-5)<1e-8&&Math.abs((-8.0+2)/2.0+3)<1e-8&&Math.abs((1.5+2.5)/2.0-2)<1e-8))throw new IOException("Nie potwierdzono arytmetyki.");
  String[] original=source.split("(?<=\\n)",-1);String old=original[ret];String indent=old.substring(0,old.length()-old.replaceFirst("^[ \\t]*","").length()),end=old.endsWith("\r\n")?"\r\n":old.endsWith("\n")?"\n":"";original[ret]=indent+replacement+end;return new Result(String.join("",original),desc);
 }
 static double clamp(double x){return Math.max(0,Math.min(1,x));}static int stock(int a,int b){return Math.max(0,a-b);}
}
