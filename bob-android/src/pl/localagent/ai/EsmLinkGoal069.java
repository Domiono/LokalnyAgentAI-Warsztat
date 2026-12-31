package pl.localagent.ai;
import java.io.*;import java.util.*;import java.util.regex.*;
/** Bounded explicit local JS module interface proof. Android never executes JavaScript. */
final class EsmLinkGoal069{
 static final String HOLD="Nie potwierdziłem jednego bezpiecznego rozwiązania interfejsu modułów JavaScript. Zakres eksportów lub zależności jest niejednoznaczny. Niczego nie zmieniłem.",STALE="Moduły JavaScript, eksporty lub zakres projektu zmieniły się podczas kontroli. Ponów diagnozę.";
 static final String ID="[A-Za-z_$][A-Za-z0-9_$]{0,80}";
 static final Pattern ITEM=Pattern.compile("("+ID+")(?:[ \\t\\r\\n]+as[ \\t\\r\\n]+("+ID+"))?"),IMP=Pattern.compile("\\bimport[ \\t\\r\\n]*\\{([^{}]{1,1000})\\}[ \\t\\r\\n]*from[ \\t\\r\\n]*(['\"])([./A-Za-z0-9_-]+\\.js)\\2[ \\t]*;"),EXPL=Pattern.compile("\\bexport[ \\t\\r\\n]*\\{([^{}]{1,1000})\\}[ \\t]*;"),EXPDECL=Pattern.compile("\\bexport[ \\t\\r\\n]+(?:(?:async[ \\t]+)?function|class)[ \\t\\r\\n]+("+ID+")\\b");
 static final Pattern EXPCONST=Pattern.compile("\\bexport[ \\t\\r\\n]+const[ \\t\\r\\n]+("+ID+")[ \\t]*=[ \\t]*(?:[+-]?[0-9]{1,14}(?:\\.[0-9]{1,8})?|true|false|null|\"[^\"\\\\\\r\\n]{0,200}\"|'[^'\\\\\\r\\n]{0,200}')[ \\t]*;");
 static boolean has(String s,String p){return Pattern.compile(p).matcher(s).find();}
 static boolean request(String text){if(text==null||text.length()>300||CodingGoalHost068.authority(text,"diagnosis")==null)return false;String t=NaturalChat.fold(text);return has(t,"\\b(?:javascript|js|modul\\w*|stron\\w*|aplikacj\\w*)\\b")&&has(t,"\\b(?:import\\w*|eksport\\w*|export\\w*|modul\\w*|podziel\\w*|rozdziel\\w*)\\b")&&has(t,"\\b(?:blad\\w*|nie uruchamia\\w*|nie dziala|nie startuje|nie laduje\\w*|brak\\w*|nie widzi)\\b")&&!has(t,"\\b(?:a potem|nastepnie|rownoczesnie|oraz)\\b");}
 static boolean relevant(String p){String n=p.substring(p.lastIndexOf('/')+1);return p.toLowerCase(Locale.ROOT).matches(".*\\.(?:js|mjs|cjs|ts|tsx|jsx)")||Arrays.asList("package.json","package-lock.json","yarn.lock","pnpm-lock.yaml").contains(n);}
 static IOException bad(){return new IOException(HOLD);}
 static boolean manifestOk(Map<String,String> sources)throws Exception{
  String body=sources.get("package.json");if(body==null)return false;StaticCheck051.Json strict=new StaticCheck051.Json(body);strict.countDuplicates=true;strict.parse();if(strict.duplicates!=0)return false;
  StaticCheck051.Json j=new StaticCheck051.Json(body);j.ws();j.require('{');j.ws();boolean module=false;if(j.take('}'))return false;
  Set<String> allowed=new HashSet<>(Arrays.asList("name","type","version","private","description","scripts","license","author"));
  while(true){j.ws();String key=j.string();if(!allowed.contains(key))return false;j.ws();j.require(':');j.ws();
   if(key.equals("type")){if(!j.string().equals("module"))return false;module=true;}
   else if(key.equals("scripts")){j.require('{');j.ws();if(!j.take('}'))while(true){j.ws();j.string();j.ws();j.require(':');j.ws();j.string();j.ws();if(j.take('}'))break;j.require(',');}}
   else j.value(0);j.ws();if(j.take('}'))break;j.require(',');
  }return module;
 }
 static String resolve(String path,String ref,Set<String> files){if(!ref.startsWith("./")&&!ref.startsWith("../")||ref.contains("\\")||ref.contains("//"))return null;
  ArrayDeque<String> parts=new ArrayDeque<>();int slash=path.lastIndexOf('/');if(slash>=0)parts.addAll(Arrays.asList(path.substring(0,slash).split("/")));
  for(String p:ref.split("/")){if(p.equals(".")||p.isEmpty())continue;if(p.equals("..")){if(parts.isEmpty())return null;parts.removeLast();}else parts.addLast(p);}
  String q=String.join("/",parts);return files.contains(q)?q:null;
 }
 static List<String[]> items(String text)throws Exception{List<String[]> out=new ArrayList<>();Set<String> seen=new HashSet<>();for(String x:text.split(",",-1)){Matcher m=ITEM.matcher(x.trim());if(!m.matches())throw bad();String a=m.group(1),b=m.group(2)==null?a:m.group(2);if(!seen.add(b))throw bad();out.add(new String[]{a,b});}if(out.isEmpty()||out.size()>30)throw bad();return out;}
 static class Imported{String ref;List<String[]> row;Imported(String r,List<String[]> v){ref=r;row=v;}}
 static class Unit{List<Imported> imports=new ArrayList<>();Map<String,String> exports=new TreeMap<>();List<int[]> lists=new ArrayList<>();boolean facade;}
 static Unit parsed(String body)throws Exception{
  if(body.length()>80000||body.contains("-----BEGIN ")||body.indexOf(0)>=0)throw bad();String clean=AndroidIdGoal069.lexical(body);if(clean.contains("`")||clean.contains("/")||has(clean,"\\b(?:require|eval|Function)\\s*\\("))throw bad();
  BitSet top=new BitSet();ArrayDeque<Character> stack=new ArrayDeque<>();
  for(int i=0;i<clean.length();i++){char c=clean.charAt(i);if("{([".indexOf(c)>=0)stack.push(c);else if("})]".indexOf(c)>=0){char want=c=='}'?'{':c==')'?'(':'[';if(stack.isEmpty()||stack.pop()!=want)throw bad();}else if((c=='i'||c=='e')&&stack.isEmpty())top.set(i);}
  if(!stack.isEmpty())throw bad();Unit unit=new Unit();Set<String> bindings=new HashSet<>();char[] rest=clean.toCharArray();Matcher token=Pattern.compile("\\b(?:import|export)\\b").matcher(clean);
  while(token.find()){int i=token.start();if(!top.get(i))throw bad();Matcher m;List<String[]> row;
   if(token.group().equals("import")){m=IMP.matcher(body);m.region(i,body.length());if(!m.lookingAt())throw bad();row=items(m.group(1));for(String[] x:row)if(!bindings.add(x[1]))throw bad();unit.imports.add(new Imported(m.group(3),row));Arrays.fill(rest,m.start(),m.end(),' ');}
   else{m=EXPL.matcher(clean);m.region(i,clean.length());if(m.lookingAt()){row=items(m.group(1));unit.lists.add(new int[]{m.start(1),m.end(1)});Arrays.fill(rest,m.start(),m.end(),' ');}
    else{m=EXPDECL.matcher(clean);m.region(i,clean.length());if(!m.lookingAt()){m=EXPCONST.matcher(body);m.region(i,body.length());if(!m.lookingAt())throw bad();}row=Collections.singletonList(new String[]{m.group(1),m.group(1)});}
    for(String[] x:row)if(unit.exports.put(x[1],x[0])!=null)throw bad();
   }
  }unit.facade=new String(rest).trim().isEmpty()&&unit.lists.size()==1&&!unit.imports.isEmpty();return unit;
 }
 static class Graph{Map<String,Unit> units=new TreeMap<>();List<String[]> missing=new ArrayList<>();}
 static Graph graph(Map<String,String> sources)throws Exception{
  Set<String> files=new TreeSet<>(),lower=new HashSet<>();for(String p:sources.keySet())if(p.endsWith(".js")){files.add(p);lower.add(p.toLowerCase(Locale.ROOT));}
  if(files.size()<3||files.size()>30)return null;Set<String> expected=new HashSet<>(files);expected.add("package.json");if(!expected.equals(sources.keySet())||!manifestOk(sources)||lower.size()!=files.size())throw bad();
  Graph g=new Graph();for(String p:files)g.units.put(p,parsed(sources.get(p)));for(Map.Entry<String,Unit> e:g.units.entrySet()){Set<String> local=new HashSet<>();for(Imported x:e.getValue().imports){String q=resolve(e.getKey(),x.ref,files);if(q==null||q.equals(e.getKey()))throw bad();for(String[] row:x.row){if(!local.add(row[1]))throw bad();if(!g.units.get(q).exports.containsKey(row[0]))g.missing.add(new String[]{e.getKey(),q,row[0]});}}}return g;
 }
 static class Result{final String answer,path,next,marker;Result(String a,String p,String n,String m){answer=a;path=p;next=n;marker=m;}}
 static Result hold(){return new Result(HOLD,null,null,null);}
 static Result inspect(Map<String,String> sources,String project,String goal){
  try{Graph g=graph(sources);if(g==null||g.missing.isEmpty())return null;String target=g.missing.get(0)[1];Set<String> names=new TreeSet<>(),callers=new TreeSet<>();for(String[] row:g.missing){if(!target.equals(row[1]))return hold();names.add(row[2]);callers.add(row[0]);}if(names.isEmpty()||names.size()>4)return hold();
   Unit f=g.units.get(target);if(!f.facade)return hold();Map<String,String[]> bind=new TreeMap<>();for(Imported x:f.imports){String q=resolve(target,x.ref,g.units.keySet());for(String[] row:x.row)bind.put(row[1],new String[]{q,row[0]});}
   Set<String> existing=new HashSet<>(f.exports.values());for(String local:existing)if(!bind.containsKey(local))return hold();
   for(String name:names){String[] b=bind.get(name);if(b==null||f.exports.containsKey(name)||!g.units.get(b[0]).exports.containsKey(b[1]))return hold();boolean sibling=false;for(String x:existing)if(bind.get(x)[0].equals(b[0]))sibling=true;if(!sibling)return hold();}
   String before=sources.get(target);int[] range=f.lists.get(0);int end=range[1];while(end>range[0]&&Character.isWhitespace(before.charAt(end-1)))end--;
   String next=before.substring(0,end)+", "+String.join(", ",names)+before.substring(end);Map<String,String> repaired=new TreeMap<>(sources);repaired.put(target,next);Graph checked=graph(repaired);if(checked==null||!checked.missing.isEmpty())return hold();
   StringBuilder marks=new StringBuilder(project).append('\n').append(goal).append('\n');for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet())marks.append(e.getKey()).append('=').append(GodotSignalRepair066.hash(e.getValue())).append('\n');String marker=GodotSignalRepair066.hash(marks.toString()+target+"\n"+GodotSignalRepair066.hash(next));
   return new Result("W "+callers.size()+" plikach modułów JavaScript kod oczekuje eksportów "+String.join(", ",names)+" z "+target+". Ten moduł już importuje te lokalne elementy kodu, lecz nie udostępnia ich w istniejącym interfejsie. Proponuję dopisać tylko brakujące nazwy eksportów, bez zmiany kodu funkcji ani plików wywołujących. Graf lokalnych eksportów po zmianie jest spójny. Nie potwierdziłem połączenia w Node ani działania aplikacji.",target,next,marker);
  }catch(Exception e){return hold();}
 }
}
