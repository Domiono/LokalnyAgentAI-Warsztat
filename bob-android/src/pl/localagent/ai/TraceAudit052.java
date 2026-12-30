package pl.localagent.ai;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
final class TraceAudit052{
 static String requested(String text){
  Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|przeanalizuj|zdiagnozuj)\\s+(?:log błędu|log bledu|raport błędu|raport bledu|log)\\s+(?:z\\s+|w\\s+)?(?:pliku\\s+)?([^\\r\\n]+?)[?!]?").matcher(text.trim());
  if(!m.matches())return null;String p=m.group(1).trim().replaceFirst("^[\\x22\\x27]","").replaceFirst("[\\x22\\x27]$","");return p.toLowerCase(Locale.ROOT).endsWith(".txt")?p:null;
 }
 static final class Location{final String path;final int line;Location(String p,int n){path=p;line=n;}}
 static List<Location> locations(String text,List<String> paths){
  Pattern pat=Pattern.compile("File\\s+\"([^\"\\r\\n]{1,400}\\.py)\",\\s+line\\s+(\\d{1,7})|res://([^\\s()<>:\"\\r\\n]{1,300}\\.gd):(\\d{1,7})");
  List<Location> out=new ArrayList<>();Set<String> seen=new HashSet<>();String[] rows=text.split("\\r?\\n");
  for(int i=0;i<Math.min(2000,rows.length);i++){
   Matcher m=pat.matcher(rows[i]);while(m.find()){
    boolean gd=m.group(3)!=null;String ref=m.group(gd?3:1).replace('\\','/');int number=Integer.parseInt(m.group(gd?4:2));
    if(number<1||Arrays.asList(ref.split("/")).contains(".."))continue;if(ref.startsWith("./"))ref=ref.substring(2);if(gd&&ref.startsWith("/"))continue;
    List<String> hits=new ArrayList<>();for(String p:paths)if(p.equals(ref)||(!gd&&ref.endsWith("/"+p)))hits.add(p);
    if(hits.size()==1&&seen.add(hits.get(0)+":"+number)){out.add(new Location(hits.get(0),number));if(out.size()>=8)return out;}
   }
  }return out;
 }
 static String text(byte[] bytes)throws Exception{return StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(bytes)).toString();}
 static String run(ProjectAudit052.Reader reader,String log,List<String> paths,boolean limited)throws Exception{
  String raw=text(ProjectAudit052.read(reader,log));List<Location> refs=locations(raw,paths);
  StringBuilder out=new StringBuilder("W logu "+ProjectAudit052.label(log)+" znalazłem "+refs.size()+" jednoznacznych odwołań do kodu w wybranym projekcie.");
  if(refs.isEmpty())out.append("\nNie znalazłem zweryfikowanej ścieżki i wiersza w wybranym projekcie.");
  for(Location loc:refs){
   out.append("\n• ").append(ProjectAudit052.label(loc.path)).append(":").append(loc.line).append(" — ");
   try{String[] lines=text(ProjectAudit052.read(reader,loc.path)).split("\\r?\\n",-1);
    if(loc.line>lines.length)out.append("obecny plik ma mniej wierszy; log może dotyczyć innej wersji.");
    else {String value=ProjectReadPolicy.scrub(lines[loc.line-1]);out.append(value.substring(0,Math.min(160,value.length())));}
   }catch(Exception e){out.append("plik niewczytany.");}
  }
  if(limited)out.append("\nSpis projektu ograniczony.");
  return out.append("\nTo wskazane miejsce w logu, nie potwierdzona przyczyna awarii. Nic nie uruchomiłem ani nie zapisałem.").toString();
 }
}
