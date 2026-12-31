package pl.localagent.ai;
import java.io.*;import java.util.*;import java.util.regex.*;import javax.xml.parsers.*;import org.w3c.dom.*;import org.xml.sax.InputSource;
final class AndroidThemeGoal069{
 static final String STALE="Manifest, zasoby lub zakres projektu Android zmieniły się podczas kontroli. Ponów diagnozę.",HOLD="Nie potwierdziłem jednej bezpiecznej poprawki zasobu motywu Android. Zależności, warianty lub nazwy są niejednoznaczne. Nie zmieniam plików.",ANDROID="http://schemas.android.com/apk/res/android",STYLE="[A-Za-z][A-Za-z0-9_.]{4,80}";
 static final Set<String> MANIFESTS=new HashSet<>(Arrays.asList("AndroidManifest.xml","app/src/main/AndroidManifest.xml","src/main/AndroidManifest.xml"));
 static boolean has(String t,String r){return Pattern.compile(r).matcher(t).find();}
 static boolean request(String text){
  if(text==null||text.length()>300||CodingGoalHost068.authority(text,"diagnosis")==null)return false;
  String t=NaturalChat.fold(text);return has(t,"\\b(?:apk|android|manifest)\\b")&&has(t,"\\b(?:nie chce sie zbudowac|nie buduje sie|nie kompiluje sie|blad kompilacji|blad budowania|nie moge zbudowac|nie dziala kompilacja)\\b")&&has(t,"\\b(?:napraw\\w*|popraw\\w*|ogarnij|sprawdz\\w*|znajdz przyczyn\\w*)\\b")&&!has(t,"\\b(?:a potem|nastepnie|rownoczesnie|oraz)\\b");
 }
 static boolean pathOk(String p){return MANIFESTS.contains(p);}
 static boolean relevant(String p){return p.equals("AndroidManifest.xml")||p.endsWith("/AndroidManifest.xml")||p.endsWith(".gradle")||p.endsWith(".gradle.kts")||p.endsWith(".aar")||has(p,"(?:^|/)res/values[^/]*/[^/]+\\.xml$");}
 static Element xml(String s)throws Exception{
  if(s.length()>80000||s.contains("<!")||s.indexOf(0)>=0)throw new IOException(HOLD);
  DocumentBuilderFactory f=DocumentBuilderFactory.newInstance();f.setNamespaceAware(true);f.setExpandEntityReferences(false);DocumentBuilder builder=f.newDocumentBuilder();
  builder.setEntityResolver((pub,sys)->{throw new org.xml.sax.SAXException(HOLD);});return builder.parse(new InputSource(new StringReader(s))).getDocumentElement();
 }
 static List<Element> children(Element e,String tag){
  List<Element> out=new ArrayList<>();NodeList rows=e.getChildNodes();for(int i=0;i<rows.getLength();i++)if(rows.item(i) instanceof Element){Element q=(Element)rows.item(i);if(tag==null||tag.equals(q.getTagName()))out.add(q);}return out;
 }
 static boolean gradleOk(Set<String> paths,Map<String,String> sources,String manifest){
  Set<String> scripts=new TreeSet<>();for(String p:paths){if(p.endsWith(".aar"))return false;if(p.endsWith(".gradle")||p.endsWith(".gradle.kts"))scripts.add(p);}
  if("AndroidManifest.xml".equals(manifest))return scripts.isEmpty();
  String build=manifest.startsWith("app/")?"app/build.gradle":"build.gradle",settings="settings.gradle";
  if(!scripts.equals(new TreeSet<>(Arrays.asList(build,settings))))return false;
  String setting=sources.get(settings).trim().replaceAll("\\s+"," ");
  if(manifest.startsWith("app/")){
   if(!setting.matches("(?:(?:rootProject\\.name\\s*=\\s*['\"][A-Za-z0-9_ -]{1,60}['\"])\\s*;?\\s*)?include\\s*(?:\\(\\s*)?['\"]:app['\"]\\s*\\)?\\s*;?"))return false;
  }else if(!setting.matches("rootProject\\.name\\s*=\\s*['\"][A-Za-z0-9_ -]{1,60}['\"]\\s*;?"))return false;
  return sources.get(build).trim().replaceAll("\\s+"," ").matches("plugins\\s*\\{\\s*id\\s*['\"]com\\.android\\.application['\"](?:\\s*version\\s*['\"][0-9.]{3,15}['\"])?\\s*;?\\s*\\}\\s*android\\s*\\{\\s*namespace\\s*['\"][A-Za-z][A-Za-z0-9_.]{2,100}['\"]\\s*;?\\s*compileSdk\\s+\\d{2}\\s*;?\\s*defaultConfig\\s*\\{\\s*(?:(?:applicationId\\s*['\"][A-Za-z][A-Za-z0-9_.]{2,100}['\"]|minSdk\\s+\\d{2}|targetSdk\\s+\\d{2}|versionCode\\s+\\d{1,8}|versionName\\s*['\"][0-9.]{1,15}['\"])\\s*;?\\s*){1,5}\\}\\s*\\}\\s*(?:dependencies\\s*\\{\\s*\\})?");
 }
 static class Result{String answer,path,next,marker;Result(String a,String p,String n,String m){answer=a;path=p;next=n;marker=m;}}
 static Result hold(){return new Result(HOLD,null,null,null);}
 static Result scan(Set<String> paths,Map<String,String> sources,String project,String goal)throws Exception{
  List<String> manifests=new ArrayList<>();for(String p:paths)if(p.equals("AndroidManifest.xml")||p.endsWith("/AndroidManifest.xml"))manifests.add(p);
  if(manifests.isEmpty())return null;if(manifests.size()!=1||!pathOk(manifests.get(0)))return hold();
  try{
   String path=manifests.get(0),prefix=path.substring(0,path.length()-"AndroidManifest.xml".length()),body=sources.get(path);Element root=xml(body);List<Element> apps=children(root,"application");
   if(!"manifest".equals(root.getTagName())||apps.size()!=1||body.contains("http://schemas.android.com/tools"))return hold();
   Element app=apps.get(0);String theme=app.getAttributeNS(ANDROID,"theme");if(!theme.startsWith("@style/"))return null;
   String old=theme.substring(7);if(!old.matches(STYLE)||!gradleOk(paths,sources,path))return hold();
   NodeList all=root.getElementsByTagName("*");for(int i=0;i<all.getLength();i++)if(all.item(i)!=app&&((Element)all.item(i)).hasAttributeNS(ANDROID,"theme"))return hold();
   Map<String,String> styles=new TreeMap<>();boolean values=false;
   for(String p:paths)if(has(p,"(?:^|/)res/values[^/]*/[^/]+\\.xml$")){
    values=true;if(!p.matches(Pattern.quote(prefix)+"res/values/[A-Za-z0-9_]+\\.xml"))return hold();
    Element rr=xml(sources.get(p));if(!"resources".equals(rr.getTagName()))return hold();for(Element n:children(rr,null)){
     if(Arrays.asList("item","public").contains(n.getTagName())&&"style".equals(n.getAttribute("type")))return hold();if(!"style".equals(n.getTagName()))continue;
     String name=n.getAttribute("name");if(!name.matches(STYLE)||styles.put(name,p)!=null)return hold();
    }
   }
   if(!values)return hold();if(styles.containsKey(old))return null;
   List<String> matches=new ArrayList<>();for(String name:styles.keySet()){int d=GodotSignalRepair066.distance(old,name);if(d>=1&&d<=2)matches.add(name);}if(matches.size()!=1)return hold();String name=matches.get(0);
   Matcher m=Pattern.compile("(android:theme\\s*=\\s*[\"'])@style/"+Pattern.quote(old)+"([\"'])").matcher(body);
   if(!m.find()||m.group(1).charAt(m.group(1).length()-1)!=m.group(2).charAt(0))return hold();
   String next=body.substring(0,m.start())+m.group(1)+"@style/"+name+m.group(2)+body.substring(m.end());if(m.find())return hold();
   if(!("@style/"+name).equals(children(xml(next),"application").get(0).getAttributeNS(ANDROID,"theme")))return hold();
   StringBuilder marks=new StringBuilder(project).append('\n').append(goal).append('\n');for(String q:paths)marks.append(q).append('\n');for(Map.Entry<String,String> e:sources.entrySet())marks.append(e.getKey()).append('=').append(GodotSignalRepair066.hash(e.getValue())).append('\n');
   return new Result("W "+path+" motyw aplikacji wskazuje nieistniejący zasób "+old+". Jedyny podobny lokalny styl to "+name+" w "+styles.get(name)+". Proponuję zmienić tylko odwołanie motywu. Nie uruchamiałem Gradle ani projektu; to kontrola statyczna lokalnych deklaracji.",path,next,GodotSignalRepair066.hash(marks.toString()+path+"\n"+GodotSignalRepair066.hash(next)));
  }catch(Exception e){return hold();}
 }
}
