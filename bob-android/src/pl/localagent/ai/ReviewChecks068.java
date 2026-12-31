package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Pending proposal review comparing existing independent cases with a local memory overlay. */
final class ReviewChecks068{
 static final String STALE="Projekt, dowody lub testy przeglądu zmieniły się podczas kontroli. Powtórz sprawdzenie.",BLOCK="Zatrzymałem zapis: ta poprawka powoduje potwierdzoną utratę wcześniej zaliczonych prób.",HOLD="Nie potwierdziłem pełnego zakresu przeglądu lokalnych testów. Nie uruchamiałem projektu ani nie zapisałem poprawki.";
 static boolean natural(String text){
  if(text==null||text.length()>300||PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text))return false;
  // Explicit fresh CSV comparison has priority over generic review.
  if(CsvPatchCompare063.request(text)!=null)return false;
  String t=NaturalChat.fold(text);if(CodingGoalHost068.EXTERNAL.matcher(t).find()||Pattern.compile("\\b(?:zapisz|zatwierdz|zastosuj|odrzuc|usun|napraw|popraw)\\b").matcher(t).find())return false;
  return Pattern.compile("\\b(?:zmian\\w*|poprawk\\w*|propozycj\\w*)\\b").matcher(t).find()&&Pattern.compile("\\b(?:zepsuj\\w*|zepsuc\\w*|wplyw\\w*|skutk\\w*|regresj\\w*|test\\w*)\\b").matcher(t).find()&&Pattern.compile("\\b(?:czy|sprawdz\\w*|przetestuj\\w*|jak|pokaz\\w*)\\b").matcher(t).find();
 }
 static class Edge{final String from,to;final int line;Edge(String f,String t,int l){from=f;to=t;line=l;}}
 static List<Edge> edges(Set<String>paths,Map<String,String>sources){
  List<Edge> out=new ArrayList<>();
  for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet()){
   String p=e.getKey();if(!p.endsWith(".py")||DiagnosisProtocol.testFile(p))continue;int i=0;
   for(String line:DiagnosisEvidence065.masked(e.getValue().replace("\r\n","\n").replace("\r","\n").split("\n",-1),".py")){
    i++;Matcher m=PythonImports052.IMPORT.matcher(line);if(!m.matches())m=PythonImports052.FROM.matcher(line);
    if(!m.matches())continue;String t=CodingReuse068.resolved(paths,sources,p,m.group(1));if(t!=null&&!t.equals(p))out.add(new Edge(p,t,i));
   }
  }return out;
 }
 static Set<String> affected(Set<String>changed,List<Edge>links){Set<String> scope=new TreeSet<>(changed);for(int n=0;n<4;n++)for(Edge e:links)if(scope.contains(e.to))scope.add(e.from);return scope;}
 static String expanded(String path,Map<String,String>sources,Set<String>paths){
  String s=sources.get(path);if(path.endsWith(".py"))try{return HelperComposition066.compose(path,paths,sources,Collections.emptyMap()).source;}catch(Exception ignored){}return s;
 }
 static class Bundles{final Map<String,CodingWorkflow068.Bundle> cases=new TreeMap<>();final List<String> unknown=new ArrayList<>();}
 static Bundles bundlemap(String path,String source,Map<String,String> csv,String project,String regular,String composed,Map<String,String> sources,Set<String> paths)throws Exception{
  Bundles x=new Bundles();String inv=ExampleMemory059.digest(new JSONArray(new TreeSet<>(paths)).toString());
  List<CodingWorkflow068.Bundle> bs=CodingWorkflow068.bundles(path,source,csv,regular,project,inv,x.unknown,sources,paths);
  JSONObject data=ExampleMemory059.checked(composed);String key=ExampleMemory059.digest(project+"\n"+path);
  if(data.has(key))try{
   JSONArray item=data.getJSONArray(key);FunctionProbe059.Function f=new FunctionProbe059.Function(source,path.endsWith(".gd"));if(!item.getString(0).equals(ExampleMemory059.signature(f)))throw new IllegalArgumentException("signature");
   JSONArray saved=item.getJSONArray(1);List<double[]> rows=new ArrayList<>();for(int i=0;i<saved.length();i++)rows.add(ExampleMemory059.numbers(saved.getJSONArray(i)));
   bs.add(CodingWorkflow068.numericBundle(path,source,rows,"zapisane próby wywołań",project,composed));
  }catch(Exception e){x.unknown.add("zapisane próby wywołań");}
  for(CodingWorkflow068.Bundle b:bs){String k=b.kind+"\n"+b.label;if(x.cases.containsKey(k))x.unknown.add(b.label);else x.cases.put(k,b);}return x;
 }
 static String example(String path,String old,String next,CodingWorkflow068.Bundle b,int n){
  try{double[]row=b.numericRows.get(n);double x=new FunctionProbe059.Function(old,path.endsWith(".gd")).call(row),y=new FunctionProbe059.Function(next,path.endsWith(".gd")).call(row);
   return " Przykład "+(n+1)+": oczekiwano "+FunctionProbe059.fmt(row[row.length-1])+", obecnie "+FunctionProbe059.fmt(x)+", po zmianie "+FunctionProbe059.fmt(y)+".";
  }catch(Exception e){return " Próba "+(n+1)+" przechodzi obecnie, ale nie przejdzie po zmianie.";}
 }
 static class Report{final String answer,marker;final int lost;final boolean compared;Report(String a,int l,boolean c,String m){answer=a;lost=l;compared=c;marker=m;}}
 static class Row{final boolean lost;final String text;Row(boolean l,String t){lost=l;text=t;}}
 static Report report(Set<String>paths,Map<String,String>sources,Map<String,String>overlay,Map<String,Map<String,String>>csvs,String project,String regular,String composed)throws Exception{
  List<Edge> links=edges(paths,sources);Set<String> scope=affected(overlay.keySet(),links);
  if(scope.size()>8)return new Report(HOLD,0,false,null);
  Map<String,String> current=new TreeMap<>(sources);current.putAll(overlay);List<Row> out=new ArrayList<>();int before=0,after=0,total=0,lost=0,gain=0,unknown=0;boolean independent=false;List<String> untested=new ArrayList<>();
  for(String p:scope){
   if(!sources.containsKey(p)||DiagnosisProtocol.testFile(p))continue;
   String aText=expanded(p,sources,paths),bText=expanded(p,current,paths);Bundles a,b;
   try{a=bundlemap(p,aText,csvs.getOrDefault(p,Collections.emptyMap()),project,regular,composed,sources,paths);b=bundlemap(p,bText,csvs.getOrDefault(p,Collections.emptyMap()),project,regular,composed,sources,paths);}
   catch(Exception e){a=new Bundles();b=new Bundles();a.unknown.add("niepełne próby");}
   if(a.cases.isEmpty()&&b.cases.isEmpty())untested.add(p);
   Set<String> unk=new HashSet<>(a.unknown);unk.addAll(b.unknown);unknown+=unk.size();if(unk.stream().anyMatch(x->!x.equals("zapisane próby")))independent=true;
   Set<String> keys=new TreeSet<>(a.cases.keySet());keys.addAll(b.cases.keySet());
   for(String key:keys){
    String label=key.substring(key.indexOf('\n')+1);if(!label.equals("zapisane w projekcie")||!overlay.containsKey(p)||!aText.equals(sources.get(p)))independent=true;
    CodingWorkflow068.Bundle aa=a.cases.get(key),bb=b.cases.get(key);
    if(aa==null||bb==null||aa.baseline.size()!=bb.baseline.size()){unknown++;out.add(new Row(false,ProjectAudit052.label(p)+" / "+ProjectAudit052.label(label)+": nieporównywalne próby."));continue;}
    int lp=0,gp=0,known=0,ab=0,bp=0;String detail="";
    for(int n=0;n<aa.baseline.size();n++){
     String x=aa.baseline.get(n),y=bb.baseline.get(n);if(x.equals("unknown")||y.equals("unknown")){unknown++;continue;}
     known++;if(x.equals("pass"))ab++;if(y.equals("pass"))bp++;
     if(x.equals("pass")&&y.equals("fail")){lp++;if(detail.isEmpty())detail=example(p,aText,bText,aa,n);}
     if(x.equals("fail")&&y.equals("pass"))gp++;
    }
    total+=known;before+=ab;after+=bp;lost+=lp;gain+=gp;
    out.add(new Row(lp>0,ProjectAudit052.label(p)+" / "+ProjectAudit052.label(label)+": przed "+ab+"/"+known+", po "+bp+"/"+known+"; utracone "+lp+"."+detail));
   }
  }
  if(!independent)return null;
  StringBuilder ans=new StringBuilder("Sprawdziłem wpływ poprawki na "+scope.size()+" powiązanych plików. Zaliczone próby: przed "+before+"/"+total+", po "+after+"/"+total+"; utracone "+lost+", naprawione "+gain+", niepotwierdzone "+unknown+".");
  int shown=0;for(Edge e:links)if(scope.contains(e.from)&&scope.contains(e.to)&&shown++<8)ans.append("\n").append(ProjectAudit052.label(e.from)).append(":").append(e.line).append(" korzysta z ").append(ProjectAudit052.label(e.to)).append(".");
  out.sort(Comparator.comparing((Row r)->!r.lost));for(Row r:out.subList(0,Math.min(12,out.size())))ans.append("\n").append(r.text);
  if(!untested.isEmpty())ans.append("\nBrak niezależnych prób: ").append(String.join(", ",untested.subList(0,Math.min(8,untested.size())))).append(".");
  if(lost>0)ans.append("\nTa propozycja pogarsza wcześniej działające wyniki. Zapis zostanie wstrzymany; trzeba poprawić propozycję i ponownie ją sprawdzić. Nie zapisałem pliku.");
  else if(unknown>0||!untested.isEmpty()||total==0)ans.append("\nCzęść zachowania pozostaje niepotwierdzona; nie jest to dowód poprawnego działania całej aplikacji.");
  else ans.append("\nNie wykryłem utraty wcześniej zaliczonych wyników w porównanych próbach.");
  ans.append("\nPorównałem rzeczywiste lokalne przykłady w pamięci; zakres obejmuje jawne importy i obsługiwane próby, nie całą aplikację. Nie uruchamiałem projektu.");if(total>0)ans.append(" Przed zapisem powtórzę kontrolę tych samych danych.");
  StringBuilder marks=new StringBuilder();for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet())marks.append(e.getKey()).append("\n").append(ExampleMemory059.digest(e.getValue())).append("\n");
  for(Map.Entry<String,Map<String,String>> e:new TreeMap<>(csvs).entrySet())for(Map.Entry<String,String> c:new TreeMap<>(e.getValue()).entrySet())marks.append(e.getKey()).append(":").append(c.getKey()).append("\n").append(ExampleMemory059.digest(c.getValue())).append("\n");
  for(Map.Entry<String,String> e:new TreeMap<>(overlay).entrySet())marks.append(e.getKey()).append("\n").append(ExampleMemory059.digest(e.getValue())).append("\n");
  String marker=ExampleMemory059.digest(project+"\n"+new JSONArray(new TreeSet<>(paths)).toString()+"\n"+ExampleMemory059.digest(regular)+"\n"+ExampleMemory059.digest(composed)+"\n"+marks);
  return new Report(ans.toString(),lost,total>0,marker);
 }
}
