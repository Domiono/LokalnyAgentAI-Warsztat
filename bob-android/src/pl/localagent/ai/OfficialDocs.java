package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.Inflater;
import java.nio.charset.StandardCharsets;
import java.net.URI;
import org.json.*;
/** Scope-limited local keyword search over public official Sphinx inventories. */
final class OfficialDocs {
 static final int CAP=2*1024*1024,INFLATED=12*1024*1024;
 static final class Root {final String name,url;Root(String n,String u){name=n;url=u;}}
 static final class Row {final String url,name,label,kind;Row(String u,String n,String l,String k){url=u;name=n;label=l;kind=k;}}
 static List<Root> roots(String query){
  String t=ResearchPolicy.fold(query);String[] names={"Blender","Godot","Python"},keys={"blender","godot","python"},defaults={"https://docs.blender.org/manual/en/latest/","https://docs.godotengine.org/en/stable/","https://docs.python.org/3/"};
  List<Root> out=new ArrayList<>();for(int i=0;i<keys.length;i++){Matcher m=Pattern.compile("\\b"+keys[i]+"\\b(?:\\s+(\\d{1,2}\\.\\d{1,2}))?").matcher(t);if(m.find()){String u=defaults[i];if(m.group(1)!=null)u=i==0?"https://docs.blender.org/manual/en/"+m.group(1)+"/":i==1?"https://docs.godotengine.org/en/"+m.group(1)+"/":"https://docs.python.org/"+m.group(1)+"/";out.add(new Root(names[i],u));}}return out;
 }
 static List<Row> parse(String root,byte[] raw)throws Exception{
  if(raw.length>CAP)throw new IOException("Za duży indeks");int pos=0;String[] headings=new String[4];
  for(int n=0;n<4;n++){int start=pos;while(pos<raw.length&&raw[pos]!=10&&pos-start<1000)pos++;if(pos>=raw.length||raw[pos]!=10)throw new IOException("Nieprawidłowy indeks");headings[n]=new String(raw,start,pos-start,StandardCharsets.UTF_8);pos++;}
  if(!headings[0].trim().equals("# Sphinx inventory version 2")||!headings[3].toLowerCase(Locale.ROOT).contains("zlib"))throw new IOException("Nieobsługiwany indeks");
  Inflater z=new Inflater();ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] buf=new byte[8192];
  try{z.setInput(raw,pos,raw.length-pos);while(!z.finished()){int n=z.inflate(buf);if(n==0){if(z.finished())break;throw new IOException("Niekompletny indeks");}if(out.size()+n>INFLATED)throw new IOException("Za duży indeks po dekompresji");out.write(buf,0,n);}}finally{z.end();}
  URI base=new URI(root);PublicWeb.validate(base);List<Row> rows=new ArrayList<>();Set<String> seen=new HashSet<>();Pattern line=Pattern.compile("(.+?)\\s+(\\S+:\\S+)\\s+(-?\\d+)\\s+(\\S+)\\s+(.*)");int count=0;
  try(BufferedReader br=new BufferedReader(new StringReader(out.toString("UTF-8")))){String l;while((l=br.readLine())!=null&&count++<100000){if(l.length()>2000)continue;Matcher m=line.matcher(l);if(!m.matches()||!Arrays.asList("std:doc","std:label").contains(m.group(2)))continue;String name=m.group(1),kind=m.group(2),location=m.group(4),display=m.group(5);if(location.endsWith("$"))location=location.substring(0,location.length()-1)+name;try{String u=base.resolve(location).toString().split("#",2)[0];URI uri=new URI(u);String path=PublicWeb.validate(uri);if(!uri.getHost().equals(base.getHost())||!u.startsWith(root)||!path.endsWith(".html")||!seen.add(u+"\n"+name))continue;rows.add(new Row(u,name,display.equals("-")?name:display,kind));}catch(Exception ignored){}}}
  return rows;
 }
 static int weight(String term){switch(term){case "glb":case "gltf":return 7;case "texture":return 4;case "export":case "import":case "model":return 3;case "scene":return 1;default:return 2;}}
 static List<Row> select(List<Row> rows,String query){Set<String> terms=new HashSet<>(Arrays.asList(ResearchPolicy.fold(query).split("[^a-z0-9]+")));terms.removeAll(Arrays.asList("blender","godot","python","4","8","3","5","format","document","docs",""));if(terms.contains("glb")||terms.contains("gltf"))terms.addAll(Arrays.asList("model","export","import","scene"));
  Map<String,Row> best=new HashMap<>();Map<String,Integer> scores=new HashMap<>();
  for(Row row:rows){Set<String> words=new HashSet<>(Arrays.asList(ResearchPolicy.fold(row.name+" "+row.label).split("[^a-z0-9]+")));int score=0;for(String term:terms)for(String w:words)if(w.equals(term)||(term.length()>=4&&w.startsWith(term))){score+=weight(term);break;}if(score<3)continue;if(row.url.contains("/classes/")||row.url.contains("/class_"))score-=5;if(row.kind.equals("std:doc"))score+=2;if(score<=0)continue;if(!scores.containsKey(row.url)||scores.get(row.url)<score){scores.put(row.url,score);best.put(row.url,row);}}
  List<Row> list=new ArrayList<>(best.values());list.sort((a,b)->{int cmp=Integer.compare(scores.get(b.url),scores.get(a.url));return cmp==0?a.url.compareTo(b.url):cmp;});return new ArrayList<>(list.subList(0,Math.min(2,list.size())));
 }
 static JSONObject search(String query)throws Exception{List<List<Row>> groups=new ArrayList<>();List<String> names=new ArrayList<>(),failed=new ArrayList<>();for(Root root:roots(query)){try{PublicWeb.Inventory raw=PublicWeb.readInventory(root.url);List<Row> parsed=parse(raw.root,raw.data);if(!parsed.isEmpty()&&raw.cacheSeconds>0)InventoryCache.put(root.url,raw.data,raw.cacheSeconds,System.nanoTime());List<Row> r=select(parsed,query);if(r.isEmpty())failed.add(root.name);else{groups.add(r);names.add(root.name);}}catch(Exception e){failed.add(root.name);}}
  if(groups.isEmpty())throw new IOException("Nie znaleziono pasujących stron w dokumentacji");JSONArray links=new JSONArray();for(int i=0;i<2;i++)for(List<Row> group:groups)if(i<group.size()&&links.length()<5){Row row=group.get(i);links.put(new JSONObject().put("url",row.url).put("label",row.label).put("snippet",""));}
  return new JSONObject().put("scope","official_docs").put("provider","Oficjalne indeksy dokumentacji: "+String.join(", ",names)+(failed.isEmpty()?"":"; niedostępne: "+String.join(", ",failed))+" (nie cały internet)").put("links",links);
 }
}
