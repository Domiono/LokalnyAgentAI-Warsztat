package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Natural sequencing over bounded local read-only handlers; all steps preflighted. */
final class NaturalReadPlan066{
 static final String PRIVATE="Plan nie został rozpoczęty: zawiera niebezpieczną ścieżkę lub dane prywatne. Nie odczytałem żadnego pliku.";
 static final String BAD="Plan nie został rozpoczęty: podaj 2–6 krótkich kolejnych odczytów lub obliczeń.";
 static String hold(int i){return "Plan nie został rozpoczęty: krok "+i+" nie jest potwierdzonym lokalnym odczytem lub obliczeniem. Niczego jeszcze nie odczytałem ani nie wykonałem.";}
 static String ambig(int i){return "Plan nie został rozpoczęty: krok "+i+" ma niejasny rodzaj pomiaru GLB. Wskaż wymiary albo metadane. Niczego jeszcze nie odczytałem.";}
 static final Pattern SEP=Pattern.compile("(?iu)\\s*[,]?\\s+(?:(?:a\\s+)?potem|nast(?:ę|e)pnie|p(?:ó|o)(?:ź|z)niej|na\\s+ko(?:ń|n)cu|po\\s+tym)\\s*[:,]?\\s+|\\s*;\\s*(?:(?:a\\s+)?(?:potem|nast(?:ę|e)pnie|p(?:ó|o)(?:ź|z)niej)\\s+)?");
 static final Pattern LEAD=Pattern.compile("(?iu)^najpierw\\s*[:,]?\\s+");
 static final Pattern HEAD=Pattern.compile("^(?:sprawdz|przeanalizuj|porownaj|podsumuj|policz|oblicz|przelicz|pokaz|czy|ile|jaki|jakie|jaka)\\b");
 static List<String> request(String text){
  if(text==null||text.contains("\r")||ReadonlyBatch065.request(text)!=null)return null;
  if(text.length()>1440)return LEAD.matcher(text.trim()).lookingAt()?Collections.emptyList():null;
  String s=text.trim();Matcher m=LEAD.matcher(s);boolean lead=m.lookingAt();if(lead)s=s.substring(m.end());
  String[] rows=SEP.split(s,-1);if(rows.length<2)return null;String first=PoliteRead066.normalize(rows[0].trim()).text;
  if(!HEAD.matcher(NaturalChat.fold(first)).lookingAt())return null;
  boolean local=false;try{local=ArtifactIntent065.PATH.matcher(first).find()||ReadonlyFollow065.parse(first)!=null||ArtifactIntent065.request(first)!=null||CsvCheck053.request(first)!=null||PngInfo052.request(first)!=null||WavCheck055.request(first)!=null||ZipMetadata056.request(first)!=null||GlbSummary053.request(first)!=null||ChatCalculator065.request(first,null)!=null||Everyday059.run(first,null)!=null;}catch(Exception ignored){}
  if(!local&&!lead)return null;
  if(rows.length>6)return Collections.emptyList();List<String> out=new ArrayList<>();
  for(String row:rows){String r=row.trim().replaceFirst("[.]+$","");if(r.isEmpty()||r.length()>300)return Collections.emptyList();out.add(r);}return out;
 }
 static class Read{String kind;String[] args;Read(String k,String[] a){kind=k;args=a;}}
 static class Step{ArrayList<Read> ops;String answer;Step(ArrayList<Read> o,String a){ops=o;answer=a;}}
 static class Plan{List<Step> steps;String error;Plan(List<Step> s,String e){steps=s;error=e;}}
 static void maybe(ArrayList<Read> xs,String k,String v){if(v!=null)xs.add(new Read(k,new String[]{v}));}
 static boolean same(ArrayList<Read> a,ArrayList<Read> b){if(a.size()!=b.size())return false;for(int i=0;i<a.size();i++)if(!a.get(i).kind.equals(b.get(i).kind)||!Arrays.equals(a.get(i).args,b.get(i).args))return false;return true;}
 static Plan prepare(List<String> rows){
  if(rows==null||rows.isEmpty())return new Plan(null,BAD);
  ArrayList<Step> out=new ArrayList<>();ReadonlyFollow065.Step previous=null;String unit=null;JSONObject calculator=null;
  for(int z=0;z<rows.size();z++)try{
   String raw=rows.get(z);if(PersonalMemory.sensitive(raw)||!ProjectReadPolicy.scrub(raw).equals(raw))return new Plan(null,PRIVATE);
   PoliteRead066.Normalized normal=PoliteRead066.normalize(raw);if(normal.hold)return new Plan(null,hold(z+1));String text=normal.text;
   ReadonlyFollow065.Cmd shortForm=ReadonlyFollow065.request(text);if(shortForm==null)shortForm=ReadonlyFollow065.request("A "+text);
   if(shortForm!=null){ReadonlyFollow065.Step rewritten=ReadonlyFollow065.rewrite(previous,shortForm);if(rewritten==null)return new Plan(null,hold(z+1));text=rewritten.command;}
   ReadonlyFollow065.Step direct=ReadonlyFollow065.parse(text);ArtifactIntent065.Cmd a=ArtifactIntent065.request(text);if(a!=null&&a.ambiguous)return new Plan(null,ambig(z+1));
   ArtifactIntent065.Cmd health=FileHealth067.explicit(text);
   ArrayList<Read> ops=new ArrayList<>();maybe(ops,"csvstructure",CsvCheck053.request(text));maybe(ops,"png",PngInfo052.request(text));maybe(ops,"wav",WavCheck055.request(text));maybe(ops,"zip",ZipMetadata056.request(text));maybe(ops,"glbmeta",GlbSummary053.request(text));
   if(ops.size()>1||direct!=null&&!ops.isEmpty())return new Plan(null,hold(z+1));if(direct!=null)ops.add(new Read(direct.kind,direct.args));
   if(a!=null){ArrayList<Read> candidate=new ArrayList<>();for(String k:a.kinds)candidate.add(new Read(k,k.equals("hash")?new String[]{a.path,null}:new String[]{a.path}));if(!ops.isEmpty()&&!same(ops,candidate))return new Plan(null,hold(z+1));ops=candidate;}
   if(health!=null){if(!ops.isEmpty())return new Plan(null,hold(z+1));for(String k:health.kinds)ops.add(new Read(k,new String[]{health.path}));}
   if(!ops.isEmpty()){Set<String> seen=new HashSet<>();for(Read r:ops)if(!seen.add(r.kind))return new Plan(null,hold(z+1));out.add(new Step(ops,null));previous=direct;unit=null;calculator=null;continue;}
   previous=null;ChatCalculator065.Cmd c=ChatCalculator065.request(text,calculator);if(c==null&&calculator!=null)c=ChatCalculator065.request("A "+text,calculator);
   if(c!=null){if(c.m.equals("chain_bad"))return new Plan(null,hold(z+1));TextWorkshop065.Result r=ChatCalculator065.run(c,calculator);out.add(new Step(new ArrayList<>(),r.text));calculator=r.anchor;unit=null;continue;}
   Everyday059.Result e=Everyday059.run(text,unit);if(e==null&&unit!=null)e=Everyday059.run("A "+text,unit);
   if(e!=null){out.add(new Step(new ArrayList<>(),e.answer));unit=e.context;calculator=null;continue;}
   return new Plan(null,hold(z+1));
  }catch(Exception e){return new Plan(null,hold(z+1));}
  return new Plan(out,null);
 }
 static String report(Step s,ReadonlyBatch065.Reader reader){
  if(s.ops.isEmpty())return s.answer;
  ArrayList<String> values=new ArrayList<>();for(Read r:s.ops){String answer;try{answer=reader.read(r.kind,r.args);if(answer==null||answer.length()>1000)answer=ReadonlyBatch065.FAIL;}catch(Exception e){answer=ReadonlyBatch065.FAIL;}values.add(answer);}return String.join("\n",values);
 }
 static ReadonlyBatch065.Result execute(Plan p,ReadonlyBatch065.Reader reader){return execute(p,reader,new ArrayList<>());}
 static ReadonlyBatch065.Result execute(Plan p,ReadonlyBatch065.Reader reader,List<String> reports){
  StringBuilder out=new StringBuilder("Wyniki kolejnych lokalnych odczytów:");boolean project=false;int i=0;
  for(Step s:p.steps){String value=report(s,reader);reports.add(value);out.append("\n").append(++i).append(". ").append(value);if(!s.ops.isEmpty())project=true;}
  out.append("\nKażdy krok ma osobny wynik. Nie uruchamiałem kodu ani sieci i nie zmieniałem plików.");return new ReadonlyBatch065.Result(out.toString(),null,project);
 }
}
