package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;

final class GodotConnections060{
 static final String NAME="[A-Za-z_][A-Za-z0-9_]*",PATH=GodotNodes057.PATH;
 static final Pattern ATTR=Pattern.compile("([A-Za-z_][A-Za-z0-9_]*)=\"([^\"\\\\\\r\\n]*)\"");
 static final String NODE="\\[node(?: [A-Za-z_][A-Za-z0-9_]*=\"[^\"\\\\\\r\\n]*\")+\\]";
 static final String CONNECTION="\\[connection(?: (?:[A-Za-z_][A-Za-z0-9_]*=\"[^\"\\\\\\r\\n]*\"|flags=\\d+))+\\]";
 static final Pattern METHOD=Pattern.compile("^(?:static\\s+)?func\\s+("+NAME+")\\s*\\(");
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|zweryfikuj)\\s+(?:połączenia|polaczenia)\\s+(?:sygnałów|sygnalow)\\s+(?:w\\s+)?(?:scenie|sceny)\\s+([A-Za-z0-9_./-]{1,160}\\.tscn)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 interface Reader{String read(String path)throws Exception;}
 static Map<String,String> attrs(String s)throws IOException{
  Map<String,String>a=new HashMap<>();Matcher m=ATTR.matcher(s);while(m.find())if(a.put(m.group(1),m.group(2))!=null)throw new IOException("duplicate");return a;
 }
 static Set<String> methods(String text){
  if(text.split("\\r?\\n").length>5000||text.contains("\"\"\"")||text.contains("'''"))return null;
  Set<String>s=new HashSet<>();for(String l:text.split("\\r?\\n")){Matcher m=METHOD.matcher(l);if(m.find())s.add(m.group(1));}return s;
 }
 static void line(List<String> rows,String s){if(rows.size()<12)rows.add(s);}
 static String report(String scene,Reader read)throws Exception{
  String[] lines=scene.split("\\r?\\n");if(lines.length>5000||lines.length==0||!lines[0].trim().matches("\\[gd_scene(?: [^\\]]+)?\\]"))throw new IOException("scene");
  Set<String> known=new HashSet<>();boolean root=false,partial=false;
  for(int i=1;i<lines.length;i++){String s=lines[i].trim();if(!s.startsWith("[node "))continue;
   Map<String,String>a=attrs(s);String name=a.get("name"),parent=a.get("parent");
   if(!s.matches(NODE)||!a.containsKey("type")||name==null||!name.matches("[A-Za-z0-9_][A-Za-z0-9_-]*")){partial=true;continue;}
   if(parent==null){if(root)partial=true;else{known.add(".");root=true;}}
   else if(root&&known.contains(parent)){String full=parent.equals(".")?name:parent+"/"+name;if(!known.add(full))partial=true;}else partial=true;
  }
  if(!root)throw new IOException("root");
  Map<String,String> refs=new HashMap<>(),attached=new HashMap<>();Set<String> invalid=new HashSet<>();List<String[]> connections=new ArrayList<>();String current=null;boolean gotRoot=false;int held=0;
  for(int i=1;i<lines.length;i++){
   String s=lines[i].trim();
   if(s.startsWith("[")){
    current=null;
    if(s.startsWith("[ext_resource ")){Map<String,String>a=attrs(s);if("Script".equals(a.get("type"))&&a.containsKey("id")&&a.containsKey("path")&&refs.put(a.get("id"),a.get("path"))!=null)throw new IOException("duplicate id");}
    else if(s.startsWith("[node ")&&s.matches(NODE)){
     Map<String,String>a=attrs(s);String name=a.get("name"),parent=a.get("parent");if(parent==null){if(!gotRoot){current=".";gotRoot=true;}}
     else if(name!=null&&a.containsKey("type")){String p=parent.equals(".")?name:parent+"/"+name;if(known.contains(p))current=p;}
    }else if(s.startsWith("[connection ")){
     if(!s.matches(CONNECTION)){held++;continue;}Map<String,String>a=attrs(s);
     String signal=a.get("signal"),src=a.get("from"),target=a.get("to"),method=a.get("method");
     if(a.size()!=4||signal==null||src==null||target==null||method==null||!signal.matches(NAME)||!method.matches(NAME)||!(src.equals(".")||src.matches(PATH))||!(target.equals(".")||target.matches(PATH))){held++;continue;}
     connections.add(new String[]{String.valueOf(i+1),signal,src,target,method});
    }
   }else if(current!=null&&s.matches("^script\\s*=.*")){
    Matcher m=Pattern.compile("script\\s*=\\s*ExtResource\\(\"([^\"\\\\]+)\"\\)").matcher(s);
    if(!m.matches()||attached.containsKey(current))invalid.add(current);else attached.put(current,m.group(1));
   }
  }
  int verified=0,missing=0,unknown=0,duplicates=0;List<String> rows=new ArrayList<>();Set<List<String>> seen=new HashSet<>();Map<String,Set<String>> cache=new HashMap<>();
  for(String[] c:connections){String n=c[0],signal=c[1],src=c[2],target=c[3],method=c[4];
   if(!seen.add(Arrays.asList(src,signal,target,method))){duplicates++;line(rows,"• wiersz "+n+": powtórzone połączenie "+src+"."+signal+" → "+(target.equals(".")?"korzeń":target)+"."+method);}
   if(!known.contains(src)||!known.contains(target)){if(partial){unknown++;line(rows,"• wiersz "+n+": węzeł niepotwierdzony (scena częściowa)");}else{missing++;line(rows,"• wiersz "+n+": brak deklaracji węzła: "+(!known.contains(src)?src:target));}continue;}
   String ref=refs.get(attached.get(target));
   if(invalid.contains(target)||ref==null||!ref.startsWith("res://")||!ref.toLowerCase(Locale.ROOT).endsWith(".gd")){unknown++;continue;}
   if(!cache.containsKey(ref)){if(cache.size()>=12){unknown++;continue;}try{cache.put(ref,methods(read.read(ref.substring(6))));}catch(Exception e){cache.put(ref,null);}}
   Set<String> local=cache.get(ref);
   if(local!=null&&local.contains(method))verified++;else{unknown++;if(local!=null)line(rows,"• wiersz "+n+": "+method+" – brak lokalnej deklaracji w "+ref.substring(6)+" (może być dziedziczona)");}
  }
  String out="Połączenia sceny: "+connections.size()+" prostych, pominięte "+held+". Metoda docelowa w lokalnym skrypcie: "+verified+"; brak węzła w statycznych deklaracjach: "+missing+"; niepotwierdzone: "+unknown+"; powtórzenia: "+duplicates+".";
  if(!rows.isEmpty())out+="\n"+String.join("\n",rows);
  if(partial)out+="\nScena częściowa lub instancjonowana: nie zgłaszam nieistniejących deklaracji jako pewnego braku.";
  return out+"\nTo audyt deklaracji, nie test silnika; nie sprawdzam wbudowanych sygnałów, dziedziczenia ani połączeń tworzonych dynamicznie. Niczego nie zmieniłem.";
 }
}
