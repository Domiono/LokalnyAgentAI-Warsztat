package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Exact explicit acceptance tests against historical typed GoalFlow evidence. */
final class GoalAcceptance069 {
 static final String HOLD="Nie potwierdziłem kryteriów lub zapisanego wyniku kontroli. Niczego nie odczytałem ponownie ani nie zmieniłem. Podaj warunki i nazwy plików z ostatniego potwierdzonego planu.";
 static final Pattern LEAD=Pattern.compile("^(?:czy (?:te|poprzednie|zapisane) wyniki spelniaja (?:warunki|wymagania):\\s*|porownaj (?:te|poprzednie|zapisane) wyniki z (?:warunkami|wymaganiami):\\s*|(?:(?:a |to )?czy |(?:sprawdz|ocen|ustal),? czy )(?:wedlug|na podstawie) (?:tych|poprzednich|ostatnich|zapisanych) (?:wynikow|pomiarow|odczytow),?\\s*(?:ze )?)");
 static final Pattern PATH=Pattern.compile("(?i)(?:plik )?([A-Za-z0-9_./-]{1,160})\\s+(.+)");
 static final String CMP="(?:(co najmniej|minimum|przynajmniej|co najwyzej|maksymalnie|nie wiecej niz|mniej niz|wiecej niz|dokladnie|rowne) )?";
 static final String[][] METRICS={
  {"png","wymiary","(?:wymiary |rozdzielczosc )?"+CMP+"([0-9]{1,8})\\s*(?:x|×|na)\\s*([0-9]{1,8})(?: (?:px|pikseli))?","^png: ([0-9]+) × ([0-9]+) pikseli;"},
  {"wav","kanały",CMP+"([0-9]{1,8}) (?:kanal|kanaly|kanalow)","^wav pcm 16-bit: ([0-9]+) kanal\\(y\\),"},
  {"wav","Hz","(?:czestotliwosc )?"+CMP+"([0-9]{1,8}) hz","^wav pcm 16-bit: [0-9]+ kanal\\(y\\), ([0-9]+) hz,"},
  {"csvstructure","kolumny",CMP+"([0-9]{1,8}) (?:kolumna|kolumny|kolumn)","^csv: separator [^;]+; kolumny ([0-9]+);"},
  {"csvstructure","rekordy",CMP+"([0-9]{1,8}) (?:rekord|rekordy|rekordow)(?: danych)?","^csv: separator [^;]+; kolumny [0-9]+; rekordy danych ([0-9]+);"},
  {"json","powtórzone klucze",CMP+"([0-9]{1,8}) (?:powtorzone klucze|powtorzonych kluczy|powtorzony klucz)","^powtorzone klucze w tych samych obiektach json: ([0-9]+)\\."}
 };
 static String norm(String text){return NaturalChat.fold(text).replaceAll("\\s+"," ").trim();}
 static boolean looks(String text){return text!=null&&LEAD.matcher(norm(text)).find();}
 static class Criterion{
  final String path,tool,label,op,evidence;final long[] wanted;
  Criterion(String p,String[] m,String op,long[] w){path=p;tool=m[0];label=m[1];this.op=op;wanted=w;evidence=m[3];}
 }
 static String op(String cmp){if(cmp==null)return "=";if(Arrays.asList("co najmniej","minimum","przynajmniej").contains(cmp))return ">=";if(Arrays.asList("co najwyzej","maksymalnie","nie wiecej niz").contains(cmp))return "<=";if(cmp.equals("mniej niz"))return "<";if(cmp.equals("wiecej niz"))return ">";return "=";}
 static List<Criterion> parse(String text){
  if(!looks(text)||text.length()>800||!GoalFlow068.validText(text))return null;
  String raw=text.trim().replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","");
  String folded=NaturalChat.fold(raw);Matcher lead=LEAD.matcher(folded);if(!lead.find()||lead.end()>raw.length()||!NaturalChat.fold(raw.substring(0,lead.end())).trim().equals(folded.substring(0,lead.end()).trim()))return null;
  String[] parts=raw.substring(lead.end()).split("(?iu)\\s*(?:,\\s*(?:a\\s+)?|\\s+(?:i|oraz)\\s+)",-1);
  if(parts.length<1||parts.length>6)return null;
  List<Criterion> out=new ArrayList<>();
  for(String part:parts){
   Matcher p=PATH.matcher(part.trim());if(!p.matches())return null;
   String path=p.group(1),body=NaturalChat.fold(p.group(2));
   if(!path.matches("(?i)[A-Za-z0-9_./-]+\\.(?:png|wav|csv|json)"))return null;
   for(String x:path.split("/",-1))if(x.isEmpty()||x.equals(".")||x.equals(".."))return null;
   if(body.equals("nie ma powtorzonych kluczy"))body="ma 0 powtorzonych kluczy";
   Matcher verb=Pattern.compile("^(?:ma|mial|miala|powinien miec|powinna miec|miec) ").matcher(body);if(!verb.find())return null;body=body.substring(verb.end());
   if(Arrays.asList("brak powtorzonych kluczy","zero powtorzonych kluczy","bez powtorzonych kluczy").contains(body))body="0 powtorzonych kluczy";
   Criterion hit=null;
   for(String[] m:METRICS){
    Matcher c=Pattern.compile(m[2]).matcher(body);if(!c.matches())continue;
    if(hit!=null)return null;long[] wanted=new long[c.groupCount()-1];
    for(int i=0;i<wanted.length;i++)wanted[i]=Long.parseLong(c.group(i+2));
    if(wanted.length==2&&(wanted[0]==0||wanted[1]==0))return null;
    hit=new Criterion(path,m,op(c.group(1)),wanted);
   }
   if(hit==null||!path.toLowerCase(Locale.ROOT).endsWith(hit.tool.equals("csvstructure")?".csv":"."+hit.tool))return null;
   for(Criterion x:out)if(x.path.equals(hit.path)&&x.tool.equals(hit.tool)&&x.label.equals(hit.label))return null;
   out.add(hit);
  }
  return out;
 }
 static String nums(long[] values){List<String> s=new ArrayList<>();for(long v:values)s.add(Long.toString(v));return String.join(" × ",s);}
 static String render(List<Criterion> criteria,List<GoalFlow068.Step> steps,List<String> reports){
  int passed=0,failed=0,unknown=0;List<String> lines=new ArrayList<>();
  for(Criterion c:criteria){
   int matches=0;long[] actual=null;
   for(int i=0;i<reports.size()&&i<steps.size();i++){
    GoalFlow068.Step step=steps.get(i);if(!c.path.equals(step.path)||!c.tool.equals(step.kind))continue;
    matches++;String report=NaturalChat.fold(reports.get(i)),prefix=NaturalChat.fold(c.path)+": ";if(c.tool.equals("json")&&report.startsWith(prefix))report=report.substring(prefix.length());Matcher r=Pattern.compile(c.evidence).matcher(report);
    if(r.find())try{long[] v=new long[r.groupCount()];for(int j=0;j<v.length;j++)v[j]=Long.parseLong(r.group(j+1));actual=v;}catch(NumberFormatException e){actual=null;}
   }
   String target="• "+c.path+" — "+c.label+" "+c.op+" "+nums(c.wanted)+": ";
   if(matches!=1||actual==null||actual.length!=c.wanted.length){unknown++;lines.add(target+"NIEPOTWIERDZONE (brak dokładnego pomiaru).");continue;}
   boolean good=true;for(int j=0;j<actual.length;j++){long x=actual[j],y=c.wanted[j];good&=c.op.equals(">=")?x>=y:c.op.equals("<=")?x<=y:c.op.equals("<")?x<y:c.op.equals(">")?x>y:x==y;}
   if(good)passed++;else failed++;lines.add(target+(good?"SPEŁNIONE":"NIESPEŁNIONE")+" (odczyt: "+nums(actual)+").");
  }
  return "Według zapisanych odczytów: spełnione "+passed+", niespełnione "+failed+", niepotwierdzone "+unknown+".\n"+String.join("\n",lines)+"\nOceniłem tylko podane kryteria na podstawie wcześniejszych lokalnych odczytów, nie bieżącą zawartość ani pełną poprawność plików. Niczego nie odczytałem ponownie ani nie zmieniłem.";
 }
}
