package pl.localagent.ai;
import java.io.*;import java.util.*;import java.util.regex.*;
/** Exact explicit local Java import graph. Never executes project source. */
final class JavaImportGroup069{
 static final String HOLD="Nie potwierdziłem jednej wspólnej naprawy importów Java. Zakres klas, zależności lub kompilacja są niejednoznaczne. Niczego nie zmieniłem.",STALE="Klasy, importy lub zakres projektu zmieniły się podczas kontroli. Ponów diagnozę.";
 static final String FQN=AndroidIdGoal069.PACKAGE;
 static final Pattern PACKAGE=Pattern.compile("(?m)^[ \\t]*package[ \\t]+("+FQN+")[ \\t]*;"),IMPORT=Pattern.compile("(?m)^[ \\t]*import[ \\t]+("+FQN+")[ \\t]*;"),CLASS=Pattern.compile("\\bpublic[ \\t]+(?:(?:final|abstract)[ \\t]+)?(?:class|interface|enum)[ \\t]+([A-Z][A-Za-z0-9_]*)\\b"),ANYCLASS=Pattern.compile("\\b(?:class|interface|enum)[ \\t]+[A-Za-z][A-Za-z0-9_]*\\b");
 static boolean has(String s,String p){return Pattern.compile(p).matcher(s).find();}
 static boolean request(String text){if(text==null||text.length()>300||CodingGoalHost068.authority(text,"diagnosis")==null)return false;String t=NaturalChat.fold(text);return has(t,"\\b(?:java|android|apk|klas\\w*|pakiet\\w*)\\b")&&has(t,"\\b(?:import\\w*|pakiet\\w*|przenios\\w*|przenies\\w*|nie znajduje klas\\w*|nie widzi klas\\w*)\\b")&&has(t,"\\b(?:nie kompiluje\\w*|nie chce sie zbudowac|nie buduje\\w*|blad\\w*|nie znajduje|nie widzi|nie dziala)\\b")&&!has(t,"\\b(?:a potem|nastepnie|rownoczesnie|oraz)\\b");}
 static boolean relevant(String p){String n=p.substring(p.lastIndexOf('/')+1);return p.toLowerCase(Locale.ROOT).matches(".*\\.(?:java|kt|kts|gradle|groovy|jar|aar|class|scala)")||Arrays.asList("AndroidManifest.xml","pom.xml","module-info.java").contains(n);}
 static boolean binary(String p){return p.toLowerCase(Locale.ROOT).matches(".*\\.(?:jar|aar|class)");}
 static boolean standard(String p){return p.startsWith("java.")||p.startsWith("javax.")||p.startsWith("android.");}
 static String simple(String p){return p.substring(p.lastIndexOf('.')+1);}
 static String pkg(String p){return p.substring(0,p.lastIndexOf('.'));}
 static IOException bad(){return new IOException(HOLD);}
 static class Hit{String name;int start,end,statementEnd;Hit(Matcher m){name=m.group(1);start=m.start(1);end=m.end(1);statementEnd=m.end();}}
 static class Unit{String path,body,clean;List<Hit> imports;Unit(String p,String b,String c,List<Hit> h){path=p;body=b;clean=c;imports=h;}}
 static class Graph{Map<String,Unit> units=new TreeMap<>();Map<String,List<String>> names=new TreeMap<>();}
 static Graph parse(Map<String,String> sources)throws Exception{
  Set<String> files=new TreeSet<>(),extra=new TreeSet<>(),man=new TreeSet<>();
  for(String p:sources.keySet())if(p.endsWith(".java"))files.add(p);else{extra.add(p);if(p.endsWith("AndroidManifest.xml"))man.add(p);}
  if(files.size()<3||files.size()>30)return null;
  if(!extra.isEmpty()&&(man.size()!=1||!AndroidThemeGoal069.pathOk(man.iterator().next())||!AndroidThemeGoal069.gradleOk(sources.keySet(),sources,man.iterator().next())||extra.stream().anyMatch(p->!p.endsWith(".gradle")&&!p.endsWith("AndroidManifest.xml"))))throw bad();
  Graph g=new Graph();Set<String> roots=new HashSet<>();
  for(String p:files){String b=sources.get(p);if(b.length()>80000||b.contains("-----BEGIN ")||b.indexOf(0)>=0)throw bad();String c=AndroidIdGoal069.lexical(b);
   List<String> packages=AndroidIdGoal069.groups(c,PACKAGE.pattern()),types=AndroidIdGoal069.groups(c,CLASS.pattern());
   if(packages.size()!=1||types.size()!=1||AndroidIdGoal069.count(c,ANYCLASS.pattern())!=1||AndroidIdGoal069.count(c,"\\bpackage\\b")!=1)throw bad();
   if(has(c,"@(?!(?:Override|Deprecated|SuppressWarnings)\\b)")||has(c,"\\b(?:AbstractProcessor|javax\\.annotation\\.processing|javax\\.tools|com\\.sun\\.source|jdk\\.compiler)\\b"))throw bad();
   Matcher decl=CLASS.matcher(c);if(!decl.find())throw bad();int depth=0;for(int i=0;i<c.length();i++){if(i==decl.start()&&depth!=0)throw bad();char ch=c.charAt(i);if(ch=='{')depth++;else if(ch=='}')depth--;if(depth<0)throw bad();}if(depth!=0)throw bad();
   Matcher im=IMPORT.matcher(c);List<Hit> hits=new ArrayList<>();Set<String> names=new HashSet<>();while(im.find()){Hit h=new Hit(im);if(!names.add(simple(h.name)))throw bad();hits.add(h);}
   if(hits.size()!=AndroidIdGoal069.count(c,"\\bimport\\b"))throw bad();
   String suffix=packages.get(0).replace('.','/')+"/"+types.get(0)+".java";if(!p.endsWith(suffix)||(p.length()>suffix.length()&&p.charAt(p.length()-suffix.length()-1)!='/'))throw bad();
   String root=p.substring(0,p.length()-suffix.length());roots.add(root);if(!Arrays.asList("","src/","src/main/java/","app/src/main/java/").contains(root))throw bad();
   String fq=packages.get(0)+"."+types.get(0);if(standard(fq)||fq.startsWith("androidx.")||g.units.put(fq,new Unit(p,b,c,hits))!=null)throw bad();g.names.computeIfAbsent(types.get(0),x->new ArrayList<>()).add(fq);
  }return roots.size()==1?g:null;
 }
 static class Result{final String answer,marker,after;final Map<String,String> edits;Result(String a,Map<String,String> e,String m,String f){answer=a;edits=e;marker=m;after=f;}}
 static Result hold(){return new Result(HOLD,null,null,null);}
 static String stamp(String project,Map<String,String> sources)throws Exception{StringBuilder s=new StringBuilder(project).append('\n');for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet())s.append(e.getKey()).append('=').append(GodotSignalRepair066.hash(e.getValue())).append('\n');return GodotSignalRepair066.hash(s.toString());}
 static Result inspect(Map<String,String> sources,String project,String goal){
  try{Graph g=parse(sources);if(g==null)return null;String old=null;List<String> caller=new ArrayList<>();List<Hit> missing=new ArrayList<>();
   for(Map.Entry<String,Unit> e:g.units.entrySet())for(Hit h:e.getValue().imports)if(!g.units.containsKey(h.name)&&!standard(h.name)){if(old!=null&&!old.equals(h.name))return hold();old=h.name;caller.add(e.getKey());missing.add(h);}
   if(old==null)return null;String name=simple(old);List<String> candidates=g.names.get(name);
   if(missing.size()<2||missing.size()>3||candidates==null||candidates.size()!=1)return hold();
   String next=candidates.get(0),target=g.units.get(next).path;String[] components=old.split("\\.");if(components.length<4||next.split("\\.").length<4)return hold();String common=components[0]+"."+components[1]+".";if(!next.startsWith(common))return hold();
   Map<String,String> edits=new TreeMap<>();int total=0;
   for(int i=0;i<missing.size();i++){String fq=caller.get(i);Unit u=g.units.get(fq);Hit h=missing.get(i);if(!fq.startsWith(common)||edits.containsKey(u.path)||pkg(fq).equals(pkg(next))||!u.body.substring(h.start,h.end).equals(old)||!has(u.clean.substring(h.statementEnd),"\\b"+Pattern.quote(name)+"\\b")||(u.body.substring(0,h.start)+u.body.substring(h.end)).contains(old))return hold();
    edits.put(u.path,u.body.substring(0,h.start)+next+u.body.substring(h.end));total+=u.body.getBytes(java.nio.charset.StandardCharsets.UTF_8).length;}
   if(total>4000)return hold();for(Map.Entry<String,String> e:sources.entrySet())if(!edits.containsKey(e.getKey())&&e.getValue().contains(old))return hold();
   Map<String,String> repaired=new TreeMap<>(sources);repaired.putAll(edits);Graph check=parse(repaired);if(check==null)return hold();
   for(Unit u:check.units.values())for(Hit h:u.imports)if(!check.units.containsKey(h.name)&&!standard(h.name))return hold();
   String after=stamp(project,repaired),mark=GodotSignalRepair066.hash(stamp(project,sources)+"\n"+goal+"\n"+after);
   return new Result("W "+edits.size()+" plikach Java znalazłem to samo nieaktualne odwołanie "+old+". Jedyna lokalna klasa o tej nazwie to "+next+" w "+target+". Wszystkie odwołania wymagają wspólnej poprawki. Graf lokalnych importów po zmianie jest spójny. Nie potwierdziłem kompilacji ani działania programu.",edits,mark,after);
  }catch(Exception e){return hold();}
 }
}
