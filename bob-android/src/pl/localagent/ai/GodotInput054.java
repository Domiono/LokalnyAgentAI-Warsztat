package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Model-free conservative Godot config input mapping read. */
final class GodotInput054{
 static final Pattern HEADER=Pattern.compile("^\\s*\\[([A-Za-z0-9_./-]+)\\]\\s*(?:;.*)?$");
 static final Pattern ACTION=Pattern.compile("^\\s*([A-Za-z_][A-Za-z0-9_.-]{0,79})\\s*=\\s*\\{\\s*$");
 static final Pattern EVENTS=Pattern.compile("^\\s*\"events\"\\s*:\\s*\\[");
 static boolean requested(String text){return Arrays.asList("sprawdz sterowanie w projekcie godot","pokaz akcje sterowania godota","sprawdz mapowanie przyciskow w godot","pokaz input map godot").contains(NaturalChat.fold(text).replaceFirst("(?<![ ?!.])[ ?!.]+$",""));}
 static boolean validBody(List<String> body){
  Deque<Character> stack=new ArrayDeque<>();stack.push('{');boolean quote=false;
  for(String line:body){boolean escaped=false;for(int i=0;i<line.length();i++){char c=line.charAt(i);
   if(quote){if(escaped){escaped=false;continue;}if(c=='\\'){escaped=true;continue;}if(c=='"')quote=false;continue;}
   if(c=='"'){quote=true;continue;}if("{[(".indexOf(c)>=0)stack.push(c);
   else if("}])".indexOf(c)>=0){char expected=c=='}'?'{':c==']'?'[':'(';if(stack.isEmpty()||stack.pop()!=expected)return false;}
  }if(quote)return false;}
  return stack.isEmpty();
 }
 static final class Entry{String name,status;Entry(String n,String s){name=n;status=s;}}
 static String status(List<String> body){
  if(body.isEmpty()||!body.get(body.size()-1).trim().equals("}")||!validBody(body))return "unknown";
  int start=-1;for(int i=0;i<body.size();i++)if(EVENTS.matcher(body.get(i)).find()){if(start>=0)return "unknown";start=i;}
  if(start<0)return "unknown";
  String rest=EVENTS.matcher(body.get(start)).replaceFirst("").trim();
  if(rest.equals("]")||rest.equals("],"))return "empty";
  if(rest.startsWith("Object(InputEvent")||(rest.isEmpty()&&start+1<body.size()&&body.get(start+1).trim().startsWith("Object(InputEvent")))return "bound";
  return "unknown";
 }
 static final class Parsed{List<Entry> entries;boolean seen,partial;Parsed(List<Entry> e,boolean s,boolean p){entries=e;seen=s;partial=p;}}
 static Parsed parse(String source){
  if(source.contains("-----BEGIN ")&&source.contains("PRIVATE KEY-----"))throw new IllegalArgumentException("Odczyt wstrzymany");
  if(source.startsWith("\ufeff"))source=source.substring(1);
  boolean active=false,seen=false,partial=false;String name=null;List<String> body=new ArrayList<>();List<Entry> entries=new ArrayList<>();
  for(String line:source.split("\\r\\n|\\r|\\n",-1)){
   Matcher h=HEADER.matcher(line);if(h.matches()){if(active){if(name!=null){entries.add(new Entry(name,status(body)));name=null;}break;}active=h.group(1).equals("input");seen|=active;continue;}
   if(!active||line.trim().startsWith(";"))continue;
   Matcher m=ACTION.matcher(line);if(m.matches()){if(name!=null)entries.add(new Entry(name,status(body)));name=null;body.clear();if(entries.size()>=100){partial=true;break;}name=m.group(1);}
   else if(name!=null){if(!line.trim().isEmpty())body.add(line);}
   else if(!line.trim().isEmpty())partial=true;
  }
  if(active&&name!=null)entries.add(new Entry(name,status(body)));
  Map<String,Integer> counts=new HashMap<>();for(Entry e:entries)counts.put(e.name,counts.getOrDefault(e.name,0)+1);
  for(Entry e:entries){if(counts.get(e.name)>1)e.status="unknown";if(e.status.equals("unknown"))partial=true;}
  return new Parsed(entries,seen,partial);
 }
 static String report(String source){
  Parsed parsed;try{parsed=parse(source);}catch(IllegalArgumentException e){return "Odczyt wstrzymany.";}
  if(!parsed.seen)return "Nie znalazłem sekcji [input] w project.godot. Wbudowane akcje Godota mogą istnieć mimo to.";
  List<Entry> entries=parsed.entries;boolean partial=parsed.partial;
  int bound=0,empty=0,unknown=0;for(Entry e:entries){if(e.status.equals("bound"))bound++;else if(e.status.equals("empty"))empty++;else {unknown++;partial=true;}}
  StringBuilder b=new StringBuilder("Akcje sterowania Godot: "+entries.size()+"; z zapisanym zdarzeniem: "+bound+"; puste: "+empty+"; niepotwierdzone: "+unknown+".");
  for(int i=0;i<Math.min(12,entries.size());i++){Entry e=entries.get(i);String n=e.name.toLowerCase(Locale.ROOT).matches(".*(?:secret|credential|password|token|private_key).*")?"[nazwa ukryta]":e.name;
   b.append("\n• ").append(n).append(": ").append(e.status.equals("bound")?"zapisane zdarzenie":e.status.equals("empty")?"brak zdarzeń":"niepotwierdzone");}
  if(partial||entries.size()>12)b.append("\nWynik ograniczony do rozpoznanej serializacji.");
  return b.append("\nTo nie test urządzenia ani pełna lista akcji silnika. Projekt pozostaje bez zmian.").toString();
 }
}
