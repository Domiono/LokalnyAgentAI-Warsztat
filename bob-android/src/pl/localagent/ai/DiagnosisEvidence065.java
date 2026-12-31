package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;

/** Bounded identifier and explicit local-call dependency evidence for ranking. */
final class DiagnosisEvidence065 {
 static final String ID="[A-Za-z_][A-Za-z_0-9]{0,80}";
 static final Pattern WORD=Pattern.compile("[A-Za-z0-9_]{2,100}"),CAMEL=Pattern.compile("(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])");
 static final String MODULE="[A-Za-z_][A-Za-z_0-9]*(?:\\.[A-Za-z_][A-Za-z_0-9]*)*";
 static final Pattern PY_FROM=Pattern.compile("^from ("+MODULE+") import ("+ID+")(?: as ("+ID+"))?\\s*(?:#.*)?$"),PY_IMPORT=Pattern.compile("^import ("+MODULE+")(?: as ("+ID+"))?\\s*(?:#.*)?$"),GD_IMPORT=Pattern.compile("^\\s*(?:const|var) ("+ID+")\\s*(?::=|=)\\s*(?:preload|load)\\(\\s*[\"']res://([A-Za-z0-9_./-]{1,140}\\.gd)[\"']\\s*\\)\\s*(?:#.*)?$");
 static Set<String> tokens(String text){
  Set<String> result=new HashSet<>();Matcher m=WORD.matcher(text);
  while(m.find()){String word=m.group();result.add(word.toLowerCase(Locale.ROOT));for(String sub:word.split("_"))for(String p:CAMEL.split(sub))if(p.length()>=2)result.add(p.toLowerCase(Locale.ROOT));}
  return result;
 }
 static Set<String> match(String text,Set<String> keys){
  Set<String> result=new HashSet<>();Matcher m=WORD.matcher(text);
  while(m.find()){String word=m.group(),lower=word.toLowerCase(Locale.ROOT);if(keys.contains(lower))result.add(lower);
   for(String sub:word.split("_"))for(String p:CAMEL.split(sub))if(p.length()>=2){lower=p.toLowerCase(Locale.ROOT);if(keys.contains(lower))result.add(lower);}}
  return result;
 }
 static int pathScore(String path,List<String> keys){return match(path,new HashSet<>(keys)).size();}
 static List<String> masked(String[] lines,String ext){
  List<String> out=new ArrayList<>();String quote=null;boolean block=false,hash=ext.equals(".py")||ext.equals(".gd");
  for(String line:lines){
   char[] chars=line.toCharArray();int i=0;
   while(i<line.length()){
    if(block){if(line.startsWith("*/",i)){chars[i]=' ';chars[i+1]=' ';i+=2;block=false;}else chars[i++]=' ';continue;}
    if(quote!=null){
     if(line.charAt(i)=='\\'){chars[i++]=' ';if(i<chars.length)chars[i++]=' ';}
     else if(line.startsWith(quote,i)){int n=quote.length();Arrays.fill(chars,i,i+n,' ');i+=n;quote=null;}
     else chars[i++]=' ';continue;
    }
    if(hash&&line.charAt(i)=='#'||!hash&&line.startsWith("//",i)){Arrays.fill(chars,i,chars.length,' ');break;}
    if(!hash&&line.startsWith("/*",i)){chars[i]=' ';chars[i+1]=' ';i+=2;block=true;continue;}
    char c=line.charAt(i);
    if(c=='\''||c=='"'||c=='`'){String q=String.valueOf(c);quote=ext.equals(".py")&&line.startsWith(q+q+q,i)?q+q+q:q;int n=quote.length();Arrays.fill(chars,i,i+n,' ');i+=n;continue;}
    i++;
   }
   out.add(new String(chars));if(quote!=null&&quote.length()==1&&!quote.equals("`"))quote=null;
  }return out;
 }
 static class Link{final String target,alias,symbol;final int line;Link(String t,String a,String s,int l){target=t;alias=a;symbol=s;line=l;}}
 static class Code{final int line;final String code;final Set<String> matches;Code(int l,String c,Set<String> m){line=l;code=c;matches=m;}}
 static class Exam{int score;final JSONArray hits=new JSONArray(),dependencies=new JSONArray();final List<Link> links=new ArrayList<>();final List<Code> writes=new ArrayList<>();}
 static Exam examine(String path,String source,List<String> keys)throws Exception{
  String ext=path.substring(path.lastIndexOf('.')).toLowerCase(Locale.ROOT);Set<String> keyset=new HashSet<>(keys),seen=new HashSet<>();String[] raw=source.replace("\r\n","\n").replace("\r","\n").split("\n",-1);
  if(raw.length>0&&raw[raw.length-1].isEmpty())raw=Arrays.copyOf(raw,raw.length-1);
  List<String> clean=masked(raw,ext);Exam e=new Exam();
  for(int i=0;i<raw.length;i++){
   String original=raw[i],code=clean.get(i);
   Matcher from,imp,gd;Link link=null;
   if(ext.equals(".py")&&original.startsWith("from ")&&code.trim().startsWith("from ")&&(from=PY_FROM.matcher(original)).matches())link=new Link(from.group(1).replace('.','/')+".py",from.group(3)==null?from.group(2):from.group(3),from.group(2),i+1);
   else if(ext.equals(".py")&&original.startsWith("import ")&&code.trim().startsWith("import ")&&(imp=PY_IMPORT.matcher(original)).matches())link=new Link(imp.group(1).replace('.','/')+".py",imp.group(2)==null?imp.group(1).split("\\.")[0]:imp.group(2),null,i+1);
   else if(ext.equals(".gd")&&(gd=GD_IMPORT.matcher(original)).matches()&&Pattern.compile("\\s*(?:const|var)\\s+").matcher(code).lookingAt())link=new Link(gd.group(2),gd.group(1),null,i+1);
   if(link!=null){if(e.links.size()<20)e.links.add(link);continue;}
   Set<String> relevant=match(code,keyset);
   if(!relevant.isEmpty()){seen.addAll(relevant);if(e.hits.length()<6){String value=ProjectReadPolicy.scrub(original);e.hits.put(new JSONObject().put("line",i+1).put("text",value.substring(0,Math.min(180,value.length()))));}}
   // Calls/shadow checks require a literal alias after its import.
   for(Link candidate:e.links)if(code.contains(candidate.alias)){e.writes.add(new Code(i+1,code,relevant));break;}
  }
  e.score=(seen.isEmpty()?1:4)*pathScore(path,keys)+5*seen.size()+Math.min(6,e.hits.length());
  if(e.hits.length()==0)for(int i=0;i<Math.min(3,raw.length);i++){String value=ProjectReadPolicy.scrub(raw[i]);e.hits.put(new JSONObject().put("line",i+1).put("text",value.substring(0,Math.min(120,value.length()))));}
  return e;
 }
 static void dependencies(List<DiagnosisProtocol.Candidate> rows,List<String> keys)throws Exception{
  Map<String,DiagnosisProtocol.Candidate> paths=new HashMap<>();Map<String,Integer> bonuses=new HashMap<>();Set<String> keyset=new HashSet<>(keys);
  for(DiagnosisProtocol.Candidate c:rows)paths.put(c.path,c);
  for(DiagnosisProtocol.Candidate c:rows){
   for(Link link:c.exam.links){
    int aliases=0;for(Link other:c.exam.links)if(other.alias.equals(link.alias))aliases++;if(aliases!=1)continue;
    DiagnosisProtocol.Candidate target=paths.get(link.target);if(target==null||target==c)continue;
    String alias=Pattern.quote(link.alias);
    Pattern call=Pattern.compile("(?<![A-Za-z0-9_.])"+alias+(link.symbol!=null?"\\s*\\(":"\\s*\\.\\s*"+ID+"\\s*\\("));
    Pattern shadow=Pattern.compile("(?<![A-Za-z0-9_.])"+alias+"\\s*(?:=|:=|\\+=|-=|\\*=|/=)(?!=)|(?:def|func)\\s+"+ID+"\\s*\\([^)]*\\b"+alias+"\\b");
    boolean rebinding=false;for(Code code:c.exam.writes)if(code.line>link.line&&shadow.matcher(code.code).find()){rebinding=true;break;}if(rebinding)continue;
    for(Code code:c.exam.writes){
     if(code.line<=link.line||!call.matcher(code.code).find())continue;
     Set<String> matched=new HashSet<>(code.matches);matched.addAll(match(link.symbol==null?link.alias:link.symbol,keyset));if(matched.isEmpty())continue;
     if(target.exam.dependencies.length()<4){
      target.exam.dependencies.put(new JSONObject().put("caller",c.path).put("line",code.line).put("import_line",link.line).put("reference",link.symbol==null?link.alias:link.symbol));
      int bonus=12+4*Math.min(4,matched.size())+(c.test?6:0);bonuses.put(target.path,Math.max(bonuses.getOrDefault(target.path,0),bonus));
     }
     break;
    }
   }
  }
  for(DiagnosisProtocol.Candidate c:rows){c.score+=bonuses.getOrDefault(c.path,0);c.exam.links.clear();c.exam.writes.clear();}
 }
 static final String BAD="Nie potwierdziłem listy kandydatów na przyczynę. Wybierz folder źródeł i opisz objaw.",STALE="Projekt lub odczytane pliki zmieniły się podczas wyszukiwania. Powtórz diagnozę.";
 static String request(String text){
  if(text==null||text.length()>1200)return null;
  Matcher m=Pattern.compile("(?iu)(?:gdzie szukać przyczyny|gdzie szukac przyczyny|pokaż podejrzane pliki|pokaz podejrzane pliki|znajdź pliki związane z objawem|znajdz pliki zwiazane z objawem):\\s*(.{3,1000})").matcher(text.trim());return m.matches()?m.group(1):null;
 }
 static class Report{final String text;final Set<String> used;Report(String t,Set<String> u){text=t;used=u;}}
 static Report report(DiagnosisProtocol.Scan scan,boolean limited)throws Exception{
  Set<String> used=new TreeSet<>();List<DiagnosisProtocol.Candidate> chosen=new ArrayList<>();for(DiagnosisProtocol.Candidate c:scan.candidates)if(c.score>0&&chosen.size()<5)chosen.add(c);
  if(chosen.isEmpty())return new Report("Nie znalazłem jednoznacznego kandydata w odczytanym kodzie. Opisz konkretnie, co nie działa.",used);
  StringBuilder out=new StringBuilder("Kandydaci na przyczynę (odczytane pliki "+scan.scanned+", bez uruchamiania):");
  for(int i=0;i<chosen.size();i++){
   DiagnosisProtocol.Candidate c=chosen.get(i);used.add(c.path);out.append("\n").append(i+1).append(". ").append(ProjectAudit052.label(c.path));
   for(int j=0;j<c.exam.dependencies.length();j++){
    JSONObject e=c.exam.dependencies.getJSONObject(j);String caller=e.getString("caller");used.add(caller);
    if(j<2)out.append("\n   Jawne wywołanie z ").append(ProjectAudit052.label(caller)).append(":").append(e.getInt("line")).append(" (import/odwołanie w wierszu ").append(e.getInt("import_line")).append(").");
   }
  }
  if(limited||scan.skipped>0)out.append("\nZakres odczytu ograniczony.");
  return new Report(out.append("\nTo priorytet dalszej diagnozy według nazw i jawnych zależności, nie dowód przyczyny. Nie zmieniłem kodu.").toString(),used);
 }
}
