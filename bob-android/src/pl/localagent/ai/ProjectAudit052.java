package pl.localagent.ai;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.text.Normalizer;
import java.util.*;
import java.util.regex.*;
import java.io.IOException;
final class ProjectAudit052{
 static final int LIMIT=40,MAX_FILE=80000,MAX_TOTAL=2000000;
 interface Reader{byte[] read(String path)throws Exception;}
 static String[] command(String text){
  String t=Normalizer.normalize(text.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim().replaceFirst("(?<![ ?!.])[ ?!.]+$","");
  if(Arrays.asList("sprawdz skladnie projektu","sprawdz skladnie wszystkich plikow","sprawdz bledy skladni w projekcie").contains(t))return new String[]{"syntax"};
  String t2=t.replaceAll("\\s*,\\s*"," ");
  if(t2.matches("(?:(?:mozesz mi |mozesz |prosze )?sprawdz(?:ic)? )?czy (?:w projekcie|w plikach projektu|w moim projekcie) (?:sa|mam) bledy skladni(?:owe)?"))return new String[]{"syntax"};
  if(t2.matches("(?:(?:mozesz mi |mozesz |prosze )?sprawdz(?:ic)? )?czy (?:w projekcie|w plikach projektu|w moim projekcie) (?:sa|mam) (?:identyczne pliki|duplikaty plikow|powtarzajace sie pliki)"))return new String[]{"duplicates"};
  if(t2.matches("(?:(?:mozesz|prosze) )?(?:znajdz|sprawdz) (?:czy mam |czy sa )?(?:identyczne|powtarzajace sie) pliki w (?:moim )?projekcie"))return new String[]{"duplicates"};

  if(Arrays.asList("znajdz identyczne pliki projektu","znajdz duplikaty plikow projektu","sprawdz powtarzajace sie pliki projektu").contains(t))return new String[]{"duplicates"};
  Matcher m=Pattern.compile("(?iu)(?:porównaj|porownaj)\\s+pliki\\s+(.+?)\\s+(?:i|oraz)\\s+(.+?)[?!]?").matcher(text.trim());
  if(m.matches()){String a=clean(m.group(1)),b=clean(m.group(2));if(!a.equals(b)&&a.matches("[^\\r\\n]{1,160}\\.[A-Za-z0-9]{1,8}")&&b.matches("[^\\r\\n]{1,160}\\.[A-Za-z0-9]{1,8}"))return new String[]{"compare",a,b};}
  return null;
 }
 static String clean(String s){return s.trim().replaceFirst("^[\\x22\\x27]","").replaceFirst("[\\x22\\x27]$","");}
 static String label(String s){s=s.replaceAll("\\p{Cntrl}","?");return s.substring(0,Math.min(160,s.length()));}
 static byte[] read(Reader r,String p)throws Exception{byte[] raw=r.read(p);if(raw==null||raw.length>MAX_FILE)throw new IOException("Nieodczytany lub za duży plik.");return raw;}
 static String hash(byte[] raw)throws Exception{byte[] sha=MessageDigest.getInstance("SHA-256").digest(raw);StringBuilder b=new StringBuilder();for(byte x:sha)b.append(String.format(Locale.ROOT,"%02x",x&255));return b.toString();}
 static String compare(Reader r,String a,String b)throws Exception{
  byte[] x=read(r,a),y=read(r,b);String head="Porównanie plików "+label(a)+" ("+x.length+" B) i "+label(b)+" ("+y.length+" B): ";
  if(Arrays.equals(x,y))return head+"Identyczne bajtowo. Nie zmieniono plików.";
  int i=0,line=1;while(i<Math.min(x.length,y.length)&&x[i]==y[i]){if(x[i]=='\n')line++;i++;}
  return head+"Różne bajtowo. Pierwsza różnica przy bajcie "+(i+1)+", w wierszu "+line+" pierwszego pliku. SHA-256: "+hash(x).substring(0,16)+"… / "+hash(y).substring(0,16)+"…. Nie zmieniono plików.";
 }
 static final class Scan{Map<String,byte[]> rows=new LinkedHashMap<>();int failed;boolean limited;}
 static Scan scan(Reader r,List<String> files,boolean limited,boolean syntax){
  Scan s=new Scan();s.limited=limited;int candidates=0,total=0;
  for(String p:files){
   if(syntax&&!p.toLowerCase(Locale.ROOT).matches(".*\\.(?:json|py|gd)$"))continue;
   if(candidates++>=LIMIT){s.limited=true;break;}
   try{byte[] raw=read(r,p);if(total+raw.length>MAX_TOTAL){s.limited=true;break;}total+=raw.length;s.rows.put(p,raw);}catch(Exception e){s.failed++;}
  }
  return s;
 }
 static String syntax(Scan s){
  int ok=0,partial=0,bad=0,unsupported=0;List<String> issues=new ArrayList<>();
  for(Map.Entry<String,byte[]> row:s.rows.entrySet()){
   String p=row.getKey(),ext=p.toLowerCase(Locale.ROOT);
   try{
    String value=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(row.getValue())).toString();
    if(ext.endsWith(".gd")){String error=GdscriptGuard049.issue(value);if(error!=null){bad++;issues.add(label(p)+": "+error.substring(0,Math.min(100,error.length())));}else partial++;}
    else if(ext.endsWith(".py"))unsupported++;
    else {new StaticCheck051.Json(value).parse();ok++;}
   }catch(Exception e){bad++;issues.add(label(p)+": błąd składni lub kodowania");}
  }
  StringBuilder out=new StringBuilder("Kontrola projektu bez modelu: odczytano "+s.rows.size()+" plików. Poprawna składnia JSON: "+ok+"; ograniczona kontrola GDScript bez wykrytej usterki: "+partial+"; Python bez pełnego parsera: "+unsupported+"; błędy: "+bad+"; nieodczytane: "+s.failed+".");
  for(String v:issues.subList(0,Math.min(8,issues.size())))out.append("\n• ").append(v);
  if(s.limited||s.failed>0||issues.size()>8)out.append("\nWynik ograniczony do części projektu.");
  return out.append("\nNie uruchomiłem kodu ani nie zmieniłem projektu.").toString();
 }
 static String duplicates(Scan s)throws Exception{
  Map<String,List<String>> groups=new LinkedHashMap<>();
  for(Map.Entry<String,byte[]> row:s.rows.entrySet())groups.computeIfAbsent(hash(row.getValue())+":"+row.getValue().length,k->new ArrayList<>()).add(row.getKey());
  List<List<String>> matches=new ArrayList<>();
  for(List<String> g:groups.values())if(g.size()>1){boolean exact=true;for(String p:g)if(!Arrays.equals(s.rows.get(p),s.rows.get(g.get(0))))exact=false;if(exact)matches.add(g);}
  StringBuilder b=new StringBuilder("Sprawdziłem bajtowo "+s.rows.size()+" plików. Grupy identyczne: "+matches.size()+"; nieodczytane: "+s.failed+".");
  for(List<String> g:matches.subList(0,Math.min(6,matches.size()))){List<String> names=new ArrayList<>();for(String p:g.subList(0,Math.min(4,g.size())))names.add(label(p));b.append("\n• ").append(String.join(" = ",names));if(g.size()>4)b.append(" (+ kolejne)");}
  if(s.limited||s.failed>0||matches.size()>6)b.append("\nWynik ograniczony, nie jest pełnym spisem projektu.");
  return b.append("\nNie usunąłem ani nie zmieniłem żadnego pliku.").toString();
 }
}
