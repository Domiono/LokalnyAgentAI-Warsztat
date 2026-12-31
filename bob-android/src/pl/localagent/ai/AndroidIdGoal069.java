package pl.localagent.ai;
import java.io.*;import java.util.*;import java.util.regex.*;import org.w3c.dom.*;
/** Narrow local Java ↔ actual layout/ID proof, never execute a user project. */
final class AndroidIdGoal069{
 static final String STALE="Kod, układ lub zakres zasobów Android zmienił się podczas kontroli. Ponów diagnozę.",HOLD="Nie potwierdziłem jednego brakującego identyfikatora widoku Android. Zasoby, zależności lub powiązanie układu są niejednoznaczne. Niczego nie zmieniłem.",ID="[a-z][a-z0-9_]{3,70}",PACKAGE="[A-Za-z][A-Za-z0-9_]*(?:\\.[A-Za-z][A-Za-z0-9_]*)+",ANDROID=AndroidThemeGoal069.ANDROID;
 static final Pattern CALL=Pattern.compile("(?m)^[ \\t]*(?:final[ \\t]+)?([A-Za-z][A-Za-z0-9_]*)[ \\t]+[A-Za-z][A-Za-z0-9_]*[ \\t]*=[ \\t]*(?:\\([ \\t]*([A-Za-z][A-Za-z0-9_]*)[ \\t]*\\)[ \\t]*)?findViewById\\(\\s*R\\.id\\.("+ID+")\\s*\\)\\s*;");
 static boolean has(String t,String r){return Pattern.compile(r).matcher(t).find();}
 static boolean request(String text){
  if(text==null||text.length()>300||CodingGoalHost068.authority(text,"diagnosis")==null)return false;
  String t=NaturalChat.fold(text);return has(t,"\\b(?:apk|android)\\b")&&has(t,"\\b(?:przycisk\\w*|pole|pola|widok\\w*|uklad\\w*|ekran\\w*|element\\w*|identyfikator\\w*|r\\.id)\\b")&&has(t,"\\b(?:nie chce sie zbudowac|nie buduje sie|nie kompiluje sie|blad kompilacji|blad budowania|nie moge zbudowac|nie dziala kompilacja)\\b")&&has(t,"\\b(?:napraw\\w*|popraw\\w*|ogarnij|sprawdz\\w*|znajdz przyczyn\\w*)\\b")&&!has(t,"\\b(?:a potem|nastepnie|rownoczesnie|oraz)\\b");
 }
 static boolean relevant(String p){return AndroidThemeGoal069.relevant(p)||p.endsWith(".java")||has(p,"(?:^|/)res/[^/]+/[^/]+\\.xml$");}
 static IOException bad(){return new IOException(HOLD);}
 static String lexical(String s)throws Exception{
  if(has(s,"\\\\u+[0-9a-fA-F]{4}")||s.contains("\"\"\"")||s.indexOf(0)>=0)throw bad();
  Matcher m=Pattern.compile("/\\*.*?\\*/|//[^\\r\\n]*|\"(?:\\\\.|[^\"\\\\\\r\\n])*\"|'(?:\\\\.|[^'\\\\\\r\\n])*'",Pattern.DOTALL).matcher(s);
  StringBuilder out=new StringBuilder();int start=0;
  while(m.find()){out.append(s,start,m.start());for(int j=m.start();j<m.end();j++){char c=s.charAt(j);out.append(c=='\r'||c=='\n'?c:' ');}start=m.end();}
  out.append(s.substring(start));String clean=out.toString();if(has(clean,"/\\*|[\"']"))throw bad();return clean;
 }
 static List<String> groups(String source,String pat){List<String> out=new ArrayList<>();Matcher m=Pattern.compile(pat).matcher(source);while(m.find())out.add(m.group(1));return out;}
 static int count(String source,String pat){int out=0;Matcher m=Pattern.compile(pat).matcher(source);while(m.find())out++;return out;}
 static class Result{String answer,path,next,marker;Result(String a,String p,String n,String m){answer=a;path=p;next=n;marker=m;}}
 static Result hold(){return new Result(HOLD,null,null,null);}
 static Result scan(Set<String> paths,Map<String,String> sources,String project,String goal)throws Exception{
  List<String> manifests=new ArrayList<>();for(String p:paths)if(p.equals("AndroidManifest.xml")||p.endsWith("/AndroidManifest.xml"))manifests.add(p);
  if(manifests.isEmpty())return null;if(manifests.size()!=1||!AndroidThemeGoal069.pathOk(manifests.get(0)))return hold();
  try{
   String manifest=manifests.get(0),prefix=manifest.substring(0,manifest.length()-"AndroidManifest.xml".length()),body=sources.get(manifest);
   Element root=AndroidThemeGoal069.xml(body);List<Element> apps=AndroidThemeGoal069.children(root,"application");
   if(!"manifest".equals(root.getTagName())||apps.size()!=1||body.contains("http://schemas.android.com/tools")||!AndroidThemeGoal069.gradleOk(paths,sources,manifest))return hold();
   String pkg=root.getAttribute("package");if(!pkg.matches(PACKAGE))return hold();
   if(!manifest.equals("AndroidManifest.xml")){
    String build=manifest.startsWith("app/")?"app/build.gradle":"build.gradle";
    if(!groups(sources.get(build),"\\bnamespace\\s*['\"]("+PACKAGE+")['\"]").equals(Collections.singletonList(pkg)))return hold();
   }
   Element app=apps.get(0);List<Element> acts=AndroidThemeGoal069.children(app,"activity");if(acts.size()!=1||!AndroidThemeGoal069.children(app,"activity-alias").isEmpty())return hold();
   String name=acts.get(0).getAttributeNS(ANDROID,"name"),cls=name.startsWith(".")?pkg+name:name.contains(".")?name:pkg+"."+name;
   if(!cls.matches(PACKAGE)||!cls.startsWith(pkg+"."))return hold();
   String expected=(manifest.equals("AndroidManifest.xml")?"src/":prefix+"java/")+cls.replace('.','/')+".java";
   List<String> javaFiles=new ArrayList<>(),layouts=new ArrayList<>(),xmls=new ArrayList<>();
   for(String p:paths){
    if(p.endsWith(".java"))javaFiles.add(p);
    if(has(p,"(?:^|/)res/layout[^/]*/[^/]+\\.xml$"))layouts.add(p);
    if(has(p,"(?:^|/)res/[^/]+/[^/]+\\.xml$"))xmls.add(p);
   }
   if(!javaFiles.equals(Collections.singletonList(expected)))return hold();if(layouts.isEmpty())return null;
   for(String p:xmls)if(!p.matches(Pattern.quote(prefix)+"res/(?:layout|values|drawable|color|menu|xml|anim|animator|mipmap)/[A-Za-z0-9_]+\\.xml"))return hold();
   String source=sources.get(expected),clean=lexical(source);
   if(!groups(clean,"\\bpackage\\s+("+PACKAGE+")\\s*;").equals(Collections.singletonList(pkg))||has(clean,"\\b(?:getIdentifier|class\\s+R|import\\s+[^;]+\\.R\\s*;|import\\s+[^;]+\\.\\*\\s*;|import\\s+static\\b)"))return hold();
   if(count(clean,"\\bclass\\s+"+Pattern.quote(cls.substring(cls.lastIndexOf('.')+1))+"\\s+extends\\s+Activity\\b")!=1||count(clean,"\\bclass\\s+")!=1)return hold();
   List<String> ls=groups(clean,"\\bsetContentView\\(\\s*R\\.layout\\.([a-z][a-z0-9_]{0,70})\\s*\\)");if(ls.size()!=1||count(clean,"\\bsetContentView\\s*\\(")!=1)return hold();
   String layout=prefix+"res/layout/"+ls.get(0)+".xml";if(!layouts.contains(layout))return hold();
   Set<String> allids=new HashSet<>();Map<String,String> local=new TreeMap<>();
   for(String p:xmls){
    Element rr=AndroidThemeGoal069.xml(sources.get(p));if(sources.get(p).contains("http://schemas.android.com/tools"))return hold();
    List<Element> nodes=new ArrayList<>();nodes.add(rr);NodeList all=rr.getElementsByTagName("*");for(int i=0;i<all.getLength();i++)nodes.add((Element)all.item(i));
    for(Element node:nodes){
     if(Arrays.asList("include","merge","ViewStub","android.view.ViewStub").contains(node.getTagName()))return hold();
     NamedNodeMap attrs=node.getAttributes();for(int i=0;i<attrs.getLength();i++){
      Node attr=attrs.item(i);String val=attr.getNodeValue();if(!val.startsWith("@+id/"))continue;
      String id=val.substring(5);if(!id.matches("[a-z][a-z0-9_]{0,70}"))return hold();allids.add(id);
      if(p.equals(layout)&&(!ANDROID.equals(attr.getNamespaceURI())||!"id".equals(attr.getLocalName())||local.put(id,node.getTagName())!=null))return hold();
     }
     StringBuilder direct=new StringBuilder();NodeList children=node.getChildNodes();for(int j=0;j<children.getLength();j++){Node q=children.item(j);if(q.getNodeType()==Node.TEXT_NODE||q.getNodeType()==Node.CDATA_SECTION_NODE)direct.append(q.getNodeValue());}String text=direct.toString().trim();if(text.contains("@+id/")){if(!text.matches("@\\+id/[a-z][a-z0-9_]{0,70}"))return hold();allids.add(text.substring(5));}
     if(Arrays.asList("item","public").contains(node.getTagName())&&"id".equals(node.getAttribute("type"))){if(!node.hasAttribute("name"))return hold();allids.add(node.getAttribute("name"));}
    }
   }
   Matcher ids=Pattern.compile("\\bR\\.id\\.([a-z][a-z0-9_]{0,70})\\b").matcher(clean);
   String old=null;int start=-1,end=-1;
   while(ids.find())if(!allids.contains(ids.group(1))){if(old!=null)return hold();old=ids.group(1);start=ids.start(1);end=ids.end(1);}
   if(old==null)return null;
   Matcher calls=CALL.matcher(clean);String typ=null;
   while(calls.find())if(calls.start(3)==start){if(typ!=null||calls.group(2)!=null&&!calls.group(2).equals(calls.group(1)))return hold();typ=calls.group(1);}
   if(typ==null||!has(clean,"\\bimport\\s+android\\.widget\\."+Pattern.quote(typ)+"\\s*;"))return hold();
   List<String> matches=new ArrayList<>();for(Map.Entry<String,String> e:local.entrySet()){int d=GodotSignalRepair066.distance(old,e.getKey());if(d>=1&&d<=2&&(e.getValue().equals(typ)||e.getValue().equals("android.widget."+typ)))matches.add(e.getKey());}
   if(matches.size()!=1||!source.substring(start,end).equals(old))return hold();
   String next=source.substring(0,start)+matches.get(0)+source.substring(end);if(has(lexical(next),"\\bR\\.id\\."+Pattern.quote(old)+"\\b"))return hold();
   StringBuilder marks=new StringBuilder(project).append('\n').append(goal).append('\n');for(String q:paths)marks.append(q).append('\n');for(Map.Entry<String,String> e:sources.entrySet())marks.append(e.getKey()).append('=').append(GodotSignalRepair066.hash(e.getValue())).append('\n');
   return new Result("W "+expected+" kod odwołuje się do nieistniejącego identyfikatora widoku "+old+". Układ "+layout+" rzeczywiście zawiera pasujący widok "+typ+" o nazwie "+matches.get(0)+". Proponuję zmienić tylko jeden identyfikator w kodzie Java; nie zmieniam układu ani Gradle. Kontrola statyczna lokalnych deklaracji, nie uruchamiałem projektu.",expected,next,GodotSignalRepair066.hash(marks.toString()+expected+"\n"+GodotSignalRepair066.hash(next)));
  }catch(Exception e){return hold();}
 }
}
