package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.math.BigDecimal;
import org.json.*;
/** Evidence cursor grounded in the actual immediately displayed answer. No external I/O. */
final class ResearchTrace068 {
 static final String KEY="evidence_trace068",HOLD="Nie potwierdziłem tej liczby w pokazanych, zachowanych cytatach. Podaj konkretną wartość z jednostką lub numer źródła; nie pobierałem stron ponownie.",NONE="Nie ma potwierdzonego odczytu źródła w bieżącym zestawieniu. Nie zgaduję i nie pobierałem stron ponownie.";
 static final Set<String> NUMBER_ASK=new HashSet<>(Arrays.asList("skad ta liczba","a skad ta liczba","skad ta wartosc","a skad ta wartosc","skad sie wziela ta liczba","a skad sie wziela ta liczba","skad sie wziela ta wartosc","skad wziales ta liczbe","a skad wziales ta liczbe","skad masz ta liczbe"));
 static final Set<String> CERTAINTY=new HashSet<>(Arrays.asList("co jest pewne","a co jest pewne","co na pewno wiadomo","a co na pewno wiadomo","co z tego jest potwierdzone","ktore informacje sa potwierdzone"));
 static final List<String> ORDINALS=Arrays.asList("pierwsze","drugie","trzecie","czwarte","piate","szoste","siodme","osme","dziewiate");
 static List<String> value(String text){
  if(text==null||text.length()>50)return null;
  String t=text.trim().replaceFirst("(?iu)^(?:ta|to|tę)\\s+","").replaceFirst("^[ ?!.]+","").replaceFirst("[ ?!.]+$","");
  Matcher m=Pattern.compile("([0-9]{1,9}(?:[.,][0-9]{1,2})?) ?(KiB|MiB|GiB|KB|MB|GB|TB|MHz|GHz|Hz|fps|FPS|ms|s|kg|km|zł|PLN|%)").matcher(t);
  if(!m.matches())m=Pattern.compile("([0-9]{1,12}(?:[.,][0-9]{1,6})?) ?(mm|cm|m|kg|g|kW|W|s|min|h|sekund|sekundy|minut|minuty|godzin|godziny)").matcher(t);
  return m.matches()?Arrays.asList(new BigDecimal(m.group(1).replace(',','.')).stripTrailingZeros().toPlainString(),m.group(2)):null;
 }
 static final class Request{final String kind;final List<String> value;final int source;Request(String k,List<String> v,int s){kind=k;value=v;source=s;}}
 static Request request(String text,JSONObject a){
  if(a==null||!"research".equals(a.optString("kind"))||text==null||text.length()>140)return null;
  String raw=text.trim(),t=ResearchPolicy.fold(raw).replaceFirst("[ .!?]+$","");
  if(NUMBER_ASK.contains(t))return new Request("number",null,0);
  if(CERTAINTY.contains(t))return new Request("certain",null,0);
  if(ResearchBasis069.ASK.contains(t))return new Request("basis",null,0);
  Matcher m=Pattern.compile("(?iu)(?:a\\s+)?sk[ąa]d(?:\\s+(?:jest|masz|wzi[ąa][łl]e[śs]))?\\s+(.+)").matcher(raw);
  if(m.matches()){List<String> v=value(m.group(1));if(v!=null)return new Request("number",v,0);}
  m=Pattern.compile("(?:(?:a|to|teraz) )?(?:(?:sprawdz|pokaz|przejrzyj|co podaje) (?:(?:jeszcze|to|te) )*)?("+String.join("|",ORDINALS)+") zrodlo").matcher(t);
  if(m.matches())return new Request("source",null,ORDINALS.indexOf(m.group(1))+1);
  List<String> v=value(raw);if(a.optJSONObject(KEY)!=null&&v!=null)return new Request("choice",v,0);
  return null;
 }
 static List<String> measure(String text){
  ResearchChecks059.Numeric068 m=ResearchChecks059.numeric068(text);
  if(m!=null)return Arrays.asList(m.number.stripTrailingZeros().toPlainString(),m.key.get(1));
  Set<List<String>> vals=new LinkedHashSet<>();for(String[] metric:ResearchMeasure067.METRICS){ResearchMeasure067.Value x=ResearchMeasure067.extract(text,metric);if(x!=null)vals.add(Arrays.asList(x.n.stripTrailingZeros().toPlainString(),x.u.equals("kw")?"kW":x.u.equals("w")?"W":x.u));}
  return vals.size()==1?vals.iterator().next():null;
 }
 static JSONObject proof(int i,JSONObject row,String quote)throws Exception{return new JSONObject().put("source",i).put("url",row.getString("url")).put("quote_digest",GoalContract068.digest(quote)).put("value",new JSONArray(measure(quote)));}
 static final class Item{final JSONObject proof,row;final String quote;final List<String> value;final int source;Item(JSONObject p,JSONObject r,String v){proof=p;row=r;quote=v;value=measure(v);source=p.optInt("source");}}
 static List<Item> visible(JSONObject a,String previous)throws Exception{
  List<Item> out=new ArrayList<>();if(previous==null||previous.isEmpty()||previous.length()>20000)return out;
  List<ResearchAudit059.Source> rows=ResearchAudit059.sources(a);
  for(int n=0;n<rows.size();n++){int i=n+1;ResearchAudit059.Source r=rows.get(n);if(!previous.contains("[S"+i+"]"))continue;
   for(String v:r.parts)if(previous.contains(v)&&measure(v)!=null){out.add(new Item(proof(i,r.row,v),r.row,v));if(out.size()>=12)return out;}
  }
  return out;
 }
 static List<Item> restore(JSONObject a,String previous)throws Exception{
  JSONObject c=a.optJSONObject(KEY);if(c==null||!GoalContract068.keys(c,"prompt_sha","proof")||previous==null||!GoalContract068.digest(previous).equals(c.optString("prompt_sha")))return null;
  JSONArray stored=c.optJSONArray("proof");List<ResearchAudit059.Source> sources=ResearchAudit059.sources(a);if(stored==null||stored.length()<1||stored.length()>12)return null;
  List<Item> out=new ArrayList<>();
  for(int j=0;j<stored.length();j++){
   JSONObject p=stored.optJSONObject(j);int i=p==null?0:p.optInt("source");
   if(p==null||!GoalContract068.keys(p,"source","url","quote_digest","value")||!(p.opt("source") instanceof Integer)||i<1||i>sources.size())return null;
   ResearchAudit059.Source r=sources.get(i-1);if(!r.row.optString("url").equals(p.optString("url")))return null;
   Item found=null;
   for(String v:r.parts)if(measure(v)!=null&&GoalContract068.digest(v).equals(p.optString("quote_digest"))&&GoalContract068.canonical(proof(i,r.row,v)).equals(GoalContract068.canonical(p))){found=new Item(p,r.row,v);break;}
   if(found==null)return null;out.add(found);
  }return out;
 }
 static JSONObject clear(JSONObject a)throws Exception{JSONObject r=new JSONObject(a.toString());r.remove(KEY);return r;}
 static String quoteLine(int i,String v,JSONObject row){
  JSONObject dates=row.optJSONObject("source_dates065");String line="[S"+i+"] "+row.optString("url")+"\n"+CaptureTime053.label(row)+"\n• „"+v+"”";
  if(dates!=null&&dates.length()>0)line+="\nPublikacja: "+SourceDates065.label(dates.optJSONObject("published"))+"; aktualizacja: "+SourceDates065.label(dates.optJSONObject("updated"))+".";
  return line;
 }
 static final class Result{final String text;final JSONObject evidence;Result(String t,JSONObject e){text=t;evidence=e;}}
 static Result choice(JSONObject a,List<Item> items)throws Exception{
  Map<List<String>,Set<Integer>> by=new LinkedHashMap<>();
  JSONArray proofs=new JSONArray();for(Item x:items){by.computeIfAbsent(x.value,k->new TreeSet<>()).add(x.source);proofs.put(x.proof);}
  List<String> variants=new ArrayList<>();for(Map.Entry<List<String>,Set<Integer>> e:by.entrySet()){List<String> ids=new ArrayList<>();for(int i:e.getValue())ids.add("[S"+i+"]");variants.add(String.join(" ",e.getKey())+" "+String.join(", ",ids));}
  String answer="W poprzedniej odpowiedzi jest kilka wartości. Którą chcesz sprawdzić? Podaj liczbę z jednostką: "+String.join(" lub ",variants)+". Nie pobierałem stron ponownie.";
  return new Result(answer,clear(a).put(KEY,new JSONObject().put("prompt_sha",GoalContract068.digest(answer)).put("proof",proofs)));
 }
 static Result derived(JSONObject a,String previous,List<String> selected)throws Exception{
  if(previous==null||a.optJSONArray("natural_matrix066")==null)return null;
  for(String[] metric:ResearchMeasure067.METRICS){
   String answer=ResearchMeasure067.answer(a,metric);if(ResearchMeasure067.HOLD.equals(answer)||!previous.equals(answer))continue;
   String target=null;for(String line:answer.split("\\n"))if(line.startsWith("Różnica (")){target=line;break;}
   if(target==null)return null;
   Matcher m=Pattern.compile(":\\s*([0-9]+(?:[.,][0-9]+)?\\s+\\S+)\\.").matcher(target);
   List<String> diff=m.find()?value(m.group(1)):null;
   List<ResearchAudit059.Source> sources=ResearchAudit059.sources(a);
   if(selected!=null&&!selected.equals(diff)){
    for(String line:answer.split("\n")){Matcher z=Pattern.compile(".+?: (.+) \\[S([1-9])\\]").matcher(line);if(!z.matches()||!selected.equals(value(z.group(1))))continue;int i=Integer.parseInt(z.group(2));if(i<1||i>sources.size())continue;
     JSONObject row=sources.get(i-1).row;List<String> body=new ArrayList<>();for(String v:ResearchAudit059.quoted(row))if(selected.equals(measure(v)))body.add(quoteLine(i,v,row));
     if(!body.isEmpty())return new Result("To wartość wejściowa powyższego obliczenia, odczytana z cytatu:\n"+String.join("\n",body)+"\nNie pobierałem stron ponownie.",clear(a));}
    return null;
   }
   StringBuilder out=new StringBuilder("To różnica obliczona lokalnie z dwóch zapisanych wartości, nie liczba zmierzona ani skopiowana z jednej strony.\n"+answer);Matcher ids=Pattern.compile("\\[S([1-9])\\]").matcher(answer);Set<Integer> done=new HashSet<>();
   while(ids.find()){int i=Integer.parseInt(ids.group(1));if(i<=sources.size()&&done.add(i)){ResearchAudit059.Source row=sources.get(i-1);List<String> body=ResearchAudit059.quoted(row.row);for(int j=0;j<Math.min(2,body.size());j++)out.append("\n"+quoteLine(i,body.get(j),row.row));}}
   out.append("\nNie pobierałem stron ponownie.");return new Result(out.toString(),clear(a));
  }return null;
 }
 static Result run(JSONObject a,String previous,Request spec)throws Exception{
  List<ResearchAudit059.Source> sources=ResearchAudit059.sources(a);if(sources.isEmpty())return new Result(NONE,clear(a));
  if("basis".equals(spec.kind)){Result derived=derived(a,previous,null);if(derived!=null)return derived;return new Result(ResearchBasis069.answer(a,previous),clear(a));}
  if("source".equals(spec.kind)){
   int i=spec.source;if(i<1||i>sources.size())return new Result(NONE,clear(a));
   ResearchAudit059.Source r=sources.get(i-1);List<String> q=ResearchAudit059.quoted(r.row);if(q.isEmpty())return new Result(NONE,clear(a));
   List<String> visible=new ArrayList<>(q);for(String v:r.parts)if(previous!=null&&previous.contains(v)&&!visible.contains(v))visible.add(v);
   StringBuilder out=new StringBuilder("Sprawdzam lokalnie zachowany odczyt źródła S"+i+".");
   for(int j=0;j<Math.min(3,visible.size());j++)out.append("\n"+quoteLine(i,visible.get(j),r.row));
   out.append("\nNie pobierałem strony ponownie; to poprzedni odczyt. Aby odczytać ją na nowo, napisz „Odśwież źródło S"+i+"”.");
   return new Result(out.toString(),clear(a));
  }
  if("certain".equals(spec.kind)){
   List<String> ids=new ArrayList<>();for(int i=1;i<=sources.size();i++)if(!ResearchAudit059.quoted(sources.get(i-1).row).isEmpty())ids.add("[S"+i+"]");if(ids.isEmpty())return new Result(NONE,clear(a));
   StringBuilder out=new StringBuilder("Mogę potwierdzić, że Bob zapisał rzeczywiste odczyty "+String.join(", ",ids)+". To potwierdzenie odczytu, nie automatycznie prawdziwości twierdzeń.");
   String q=a.optString("research_query");if(!q.isEmpty())out.append("\n"+ResearchSynthesis068.assess(a,q,false,true).report);
   else out.append("\n"+ResearchAudit059.result(a,ResearchAudit059.request("Oceń wiarygodność źródeł")).answer);
   // Preserve only exact source-bound quotations from the immediate visible answer.
   List<ResearchBasis069.Item> shown=ResearchBasis069.visible(a,previous);
   if(!shown.isEmpty()){
    out.append("\nDokładnie cytowane wcześniej fragmenty (nie nowe potwierdzenie):");
    for(int j=0;j<Math.min(6,shown.size());j++){
     ResearchBasis069.Item x=shown.get(j);out.append("\n").append(quoteLine(x.source,x.quote,x.row));
    }
   }
   out.append("\nNie pobierałem stron ponownie.");return new Result(out.toString(),clear(a));
  }
  List<Item> items;
  if("number".equals(spec.kind)){Result derived=derived(a,previous,spec.value);if(derived!=null)return derived;items=a.optJSONObject(KEY)!=null?restore(a,previous):visible(a,previous);}
  else{items=restore(a,previous);if(items==null)return new Result(HOLD,clear(a));}
  if(items==null||items.isEmpty())return new Result(HOLD,clear(a));
  Set<List<String>> values=new LinkedHashSet<>();for(Item x:items)values.add(x.value);
  List<String> selected=spec.value;if(selected==null&&values.size()>1)return choice(a,items);if(selected==null)selected=values.iterator().next();
  List<Item> chosen=new ArrayList<>();for(Item x:items)if(selected.equals(x.value))chosen.add(x);
  if(chosen.isEmpty())return ("choice".equals(spec.kind)||a.optJSONObject(KEY)!=null)?choice(a,items):new Result(HOLD,clear(a));
  StringBuilder out=new StringBuilder("Wartość "+String.join(" ",selected)+" pochodzi z następujących zapisanych fragmentów rzeczywiście odczytanych stron:");
  for(Item x:chosen)out.append("\n"+quoteLine(x.source,x.quote,x.row));
  out.append("\nTo deklaracja w cytacie, nie nowy pomiar ani potwierdzenie prawdziwości. Nie pobierałem stron ponownie.");
  return new Result(out.toString(),clear(a));
 }
}
