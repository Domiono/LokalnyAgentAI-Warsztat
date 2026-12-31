package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.w3c.dom.*;
/** Exact local missing internal Android Activity declaration, no project execution. */
final class AndroidActivityGoal069 {
 static final String STALE="Manifest, kod ekranów lub zakres projektu Android zmienił się podczas kontroli. Ponów diagnozę.",HOLD="Nie potwierdziłem jednego brakującego wewnętrznego ekranu Android w manifeście. Niczego nie zmieniłem.",ID="[A-Za-z][A-Za-z0-9_]{0,63}",PACKAGE=AndroidIdGoal069.PACKAGE,ANDROID=AndroidThemeGoal069.ANDROID;
 static final Pattern CALL=Pattern.compile("(?<![.\\w])startActivity\\s*\\(\\s*new\\s+Intent\\s*\\(\\s*(?:(("+ID+")\\s*\\.\\s*)?this)\\s*,\\s*("+ID+")\\s*\\.\\s*class\\s*\\)\\s*\\)\\s*;");
 static boolean request(String q){
  if(q==null||q.length()>300||CwdPathGoal069.allowed(q)==null)return false;
  String t=NaturalChat.fold(q);
  return CwdPathGoal069.has(t,"apk|android|activity")&&CwdPathGoal069.has(t,"ekran\\w*|stron\\w*|okn\\w*|activity|widok\\w*")&&CwdPathGoal069.has(t,"otwiera\\w*|przejsc\\w*|przelacz\\w*|klik\\w*|activitynotfoundexception")&&CwdPathGoal069.has(t,"nie|blad\\w*|zamyka\\w*|awari\\w*|crash\\w*|activitynotfoundexception")&&!CwdPathGoal069.has(t,"a potem|nastepnie|rownoczesnie|oraz");
 }
 static boolean relevant(String p){return p.equals("AndroidManifest.xml")||p.endsWith("/AndroidManifest.xml")||p.matches(".*\\.(java|kt|class|jar|aar|gradle|gradle\\.kts)");}
 static boolean unsupported(String p){return p.matches(".*\\.(kt|class|jar|aar)");}
 static String simple(String p){return p.substring(p.lastIndexOf('.')+1);}
 static String attr(Element e,String n,String fallback){return e.hasAttributeNS(ANDROID,n)?e.getAttributeNS(ANDROID,n):fallback;}
 static String cname(String n,String pkg){return n.startsWith(".")?pkg+n:n.contains(".")?n:pkg+"."+n;}
 static class Fact{String name,fqn,pkg,clean;boolean activity;List<String> imports;}
 static Fact fact(String path,String body,String root)throws Exception{
  String clean=AndroidIdGoal069.lexical(body);List<String> packages=AndroidIdGoal069.groups(clean,"\\bpackage\\s+("+PACKAGE+")\\s*;"),declared=AndroidIdGoal069.groups(clean,"\\b(?:class|interface|enum|record)\\s+("+ID+")\\b");
  if(packages.size()!=1||declared.size()!=1)return null;
  Fact f=new Fact();f.name=declared.get(0);f.pkg=packages.get(0);f.fqn=f.pkg+"."+f.name;f.clean=clean;
  if(!path.equals(root+f.fqn.replace('.','/')+".java"))return null;
  f.imports=new ArrayList<>();Set<String> names=new HashSet<>();for(String imp:AndroidIdGoal069.groups(clean,"\\bimport\\s+([^;]+);")){imp=imp.trim();if(!imp.matches(PACKAGE)||!names.add(simple(imp)))return null;f.imports.add(imp);}
  f.activity=AndroidIdGoal069.has(clean,"\\bpublic\\s+(?:final\\s+)?class\\s+"+Pattern.quote(f.name)+"\\s+extends\\s+Activity\\s*\\{")&&Collections.frequency(f.imports,"android.app.Activity")==1&&!AndroidIdGoal069.has(clean,"\\b(?:abstract|native)\\b")&&!AndroidIdGoal069.has(clean,"\\b"+Pattern.quote(f.name)+"\\s*\\(");
  return f;
 }
 static class Result{String path,next,marker,answer;Result(String p,String n,String t,List<String> callers){path=p;next=n;answer="Zarejestrowany ekran "+String.join(", ",new TreeSet<>(callers))+" próbuje otworzyć istniejący ekran "+t+", którego brakuje w "+p+". Dodałem w propozycji tylko deklarację wewnętrzną exported=false, bez dodatkowych filtrów i uprawnień. Kontrola statyczna kodu i manifestu, nie uruchomiłem projektu.";}}
 static Result scan(Set<String> paths,Map<String,String> sources,String project,String goal)throws Exception{
  List<String> manifests=new ArrayList<>();for(String p:paths)if(p.equals("AndroidManifest.xml")||p.endsWith("/AndroidManifest.xml"))manifests.add(p);
  if(manifests.size()!=1||!AndroidThemeGoal069.pathOk(manifests.get(0))||paths.stream().anyMatch(AndroidActivityGoal069::unsupported))return null;
  String manifest=manifests.get(0),body=sources.get(manifest);Element r=AndroidThemeGoal069.xml(body);List<Element> apps=AndroidThemeGoal069.children(r,"application");
  if(!r.getTagName().equals("manifest")||apps.size()!=1||body.contains("http://schemas.android.com/tools")||!AndroidThemeGoal069.children(r,"instrumentation").isEmpty()||!AndroidThemeGoal069.gradleOk(paths,sources,manifest))return null;
  Element app=apps.get(0);String pkg=r.getAttribute("package");
  if(!pkg.matches(PACKAGE)||!AndroidThemeGoal069.children(app,"activity-alias").isEmpty()||!attr(app,"enabled","true").equals("true")||!attr(app,"name","").isEmpty()||!attr(app,"permission","").isEmpty())return null;
  if(!manifest.equals("AndroidManifest.xml")){
   String build=manifest.startsWith("app/")?"app/build.gradle":"build.gradle";if(!AndroidIdGoal069.groups(sources.get(build),"\\bnamespace\\s*['\"]("+PACKAGE+")['\"]").equals(Collections.singletonList(pkg)))return null;
  }
  Map<String,Element> registered=new TreeMap<>();
  for(Element activity:AndroidThemeGoal069.children(app,"activity")){
   String n=attr(activity,"name","");if(n.isEmpty()||n.contains("$"))return null;String fqn=cname(n,pkg);if(!fqn.matches(PACKAGE)||registered.put(fqn,activity)!=null)return null;
  }
  if(registered.isEmpty())return null;
  String prefix=manifest.substring(0,manifest.length()-"AndroidManifest.xml".length()),root=prefix.isEmpty()?"src/":prefix+"java/";
  Map<String,Fact> facts=new TreeMap<>();int count=0;for(String p:paths)if(p.endsWith(".java")){if(++count>30)return null;Fact f=fact(p,sources.get(p),root);if(f==null||f.name.equals("Activity")||f.name.equals("Intent")||facts.put(f.fqn,f)!=null)return null;}
  if(count<2||!facts.keySet().containsAll(registered.keySet()))return null;
  Map<String,List<String>> missing=new TreeMap<>();
  for(Map.Entry<String,Element> entry:registered.entrySet()){
   String fqn=entry.getKey();Fact f=facts.get(fqn);String s=f.clean;Matcher hit=CALL.matcher(s);int calls=AndroidIdGoal069.count(s,"\\bstartActivity\\s*\\(");
   if(calls==0)continue;
   if(!f.activity||!attr(entry.getValue(),"enabled","true").equals("true")||Collections.frequency(f.imports,"android.content.Intent")!=1||AndroidIdGoal069.has(s,"\\b(?:startActivityForResult|setClassName|setComponent)\\s*\\("))return null;
   boolean anonymous=AndroidIdGoal069.has(s,"\\bnew\\s+"+ID+"\\s*\\([^;{}]*\\)\\s*\\{");int matched=0;
   while(hit.find()){
    matched++;String qualifier=hit.group(2),target=hit.group(3),dest=f.pkg+"."+target;
    if(qualifier!=null&&!qualifier.equals(f.name)||qualifier==null&&anonymous)return null;
    for(String imp:f.imports)if(simple(imp).equals(target)&&!imp.equals(dest))return null;
    if(!facts.containsKey(dest)||!facts.get(dest).activity)return null;
    if(!registered.containsKey(dest))missing.computeIfAbsent(dest,k->new ArrayList<>()).add(fqn);
   }
   if(calls!=matched)return null;
  }
  if(missing.size()!=1)return null;String target=missing.keySet().iterator().next();
  Matcher close=Pattern.compile("(?m)^([ \\t]*)</application>[ \\t]*(?=\\r?$)").matcher(body);
  if(!close.find()||!body.contains("xmlns:android=\"http://schemas.android.com/apk/res/android\""))return null;
  int at=close.start();String nl=body.contains("\r\n")?"\r\n":"\n",insert=close.group(1)+"    <activity android:name=\""+target+"\" android:exported=\"false\" />"+nl;
  if(close.find())return null;String next=body.substring(0,at)+insert+body.substring(at);Element after=AndroidThemeGoal069.xml(next),newApp=AndroidThemeGoal069.children(after,"application").get(0);
  List<Element> added=new ArrayList<>();for(Element e:AndroidThemeGoal069.children(newApp,"activity"))if(attr(e,"name","").equals(target))added.add(e);
  if(added.size()!=1||added.get(0).getAttributes().getLength()!=2||!attr(added.get(0),"exported","").equals("false")||!AndroidThemeGoal069.children(added.get(0),null).isEmpty())return null;
  Result result=new Result(manifest,next,target,missing.get(target));StringBuilder mark=new StringBuilder(project).append("\n").append(goal);
  for(String p:paths)mark.append("\n").append(p).append(":").append(GodotSignalRepair066.hash(sources.get(p)));
  result.marker=GodotSignalRepair066.hash(mark.append("\n").append(GodotSignalRepair066.hash(next)).toString());return result;
 }
}
