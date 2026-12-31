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
 // Sphinx may list the same URL/name more than once. Keep the first
 // record in insertion order without retaining a second concatenated key.
 static final class Row {
  final String url,name,label,kind,fragment;
  Row(String u,String n,String l,String k){this(u,n,l,k,"");}
  Row(String u,String n,String l,String k,String f){url=u;name=n;label=l;kind=k;fragment=f;}
  @Override public int hashCode(){return 31*(31*url.hashCode()+name.hashCode())+fragment.hashCode();}
  @Override public boolean equals(Object other){
   if(!(other instanceof Row))return false;
   Row row=(Row)other;
   return url.equals(row.url)&&name.equals(row.name)&&fragment.equals(row.fragment);
  }
 }
 static List<Root> roots(String query){
  String t=ResearchPolicy.fold(query);String[] names={"Blender","Godot","Python"},keys={"blender","godot","python"},defaults={"https://docs.blender.org/manual/en/latest/","https://docs.godotengine.org/en/stable/","https://docs.python.org/3/"};
  List<Root> out=new ArrayList<>();for(int i=0;i<keys.length;i++){Matcher m=Pattern.compile("\\b"+keys[i]+"\\b(?:\\s+(\\d{1,2}\\.\\d{1,2}))?").matcher(t);if(m.find()){String u=defaults[i];if(m.group(1)!=null)u=i==0?"https://docs.blender.org/manual/en/"+m.group(1)+"/":i==1?"https://docs.godotengine.org/en/"+m.group(1)+"/":"https://docs.python.org/"+m.group(1)+"/";out.add(new Root(names[i],u));}}return out;
 }
 private static final Pattern ENTRY=Pattern.compile("(.+?)\\s+(\\S+:\\S+)\\s+(-?\\d+)\\s+(\\S+)\\s+(.*)");
 private static final int LINE_LIMIT=2000, RECORD_LIMIT=100000;

 static List<Row> parse(String root,byte[] raw)throws Exception {
  return parse(root,raw,ResearchStop059::check);
 }

 static List<Row> parse(String root,byte[] raw,Runnable checkpoint)throws Exception {
  return parse(root,raw,checkpoint,false);
 }

 // Optional experimental object lookup; legacy callers retain std-only parsing.
 static List<Row> parse(String root,byte[] raw,Runnable checkpoint,boolean symbols)throws Exception {
  checkpoint.run();
  if(raw==null||raw.length>CAP)throw new IOException("Za duży indeks");
  int pos=0;
  String[] headings=new String[4];
  for(int n=0;n<4;n++){
   int start=pos;
   while(pos<raw.length&&raw[pos]!=10&&pos-start<1000)pos++;
   if(pos>=raw.length||raw[pos]!=10)throw new IOException("Nieprawidłowy indeks");
   headings[n]=new String(raw,start,pos-start,StandardCharsets.UTF_8);
   pos++;
  }
  if(!headings[0].trim().equals("# Sphinx inventory version 2")
    ||!headings[3].toLowerCase(Locale.ROOT).contains("zlib"))throw new IOException("Nieobsługiwany indeks");

  URI base=new URI(root);
  PublicWeb.validate(base);
  Set<Row> rows=new LinkedHashSet<>();
  Map<String,String> pages=new HashMap<>();
  Inflater z=new Inflater();
  byte[] block=new byte[16384],line=new byte[LINE_LIMIT*4];
  int total=0,count=0,size=0;
  boolean cr=false;
  try {
   z.setInput(raw,pos,raw.length-pos);
   while(!z.finished()){
    checkpoint.run();
    int n=z.inflate(block);
    if(n==0&&!z.finished())throw new IOException("Niekompletny indeks");
    total+=n;
    if(total>INFLATED)throw new IOException("Za duży indeks po dekompresji");
    // Check the whole compressed stream even once enough rows were read.
    // Split on ASCII CR/LF bytes, never in the middle of a UTF-8 character.
    for(int i=0;i<n&&count<RECORD_LIMIT;i++){
     byte b=block[i];
     if(cr&&b=='\n'){cr=false;continue;}
     cr=b=='\r';
     if(cr||b=='\n'){
      if((count++&127)==0)checkpoint.run();
      entry(base,root,rows,pages,line,size,symbols);
      size=0;
     }else{
      if(size<line.length)line[size]=b;
      size++;
     }
    }
   }
   if(z.getRemaining()!=0)throw new IOException("Nadmiarowe dane na końcu indeksu.");
   if(count<RECORD_LIMIT&&size>0)entry(base,root,rows,pages,line,size,symbols);
  }finally{z.end();}
  checkpoint.run();
  return new ArrayList<>(rows);
 }

 private static void entry(URI base,String root,Set<Row> rows,Map<String,String> pages,byte[] bytes,int size,boolean symbols){
  if(size==0||size>bytes.length)return;
  String line=new String(bytes,0,size,StandardCharsets.UTF_8);
  if(line.length()>LINE_LIMIT||(!symbols&&!line.contains("std:doc")&&!line.contains("std:label")))return;
  Matcher m=ENTRY.matcher(line);
  if(!m.matches())return;
  String name=m.group(1),kind=m.group(2),location=m.group(4),display=m.group(5);
  if(!kind.equals("std:doc")&&!kind.equals("std:label")&&!(symbols&&(kind.startsWith("py:")||kind.startsWith("gd:")||kind.startsWith("cpp:")||kind.startsWith("std:"))))return;
  if(location.endsWith("$"))location=location.substring(0,location.length()-1)+name;
  // Multiple labels can point to sections on one page. Share the
  // validated address, but never across versions, roots or requests.
  int hash=location.indexOf('#');
  String fragment=symbols&&hash>=0?location.substring(hash+1):"";
  if(hash>=0)location=location.substring(0,hash);
  String address=pages.get(location);
  if(address==null){
   try{
    URI uri=base.resolve(location);
    String path=PublicWeb.validate(uri);
    address=uri.toString();
    if(!uri.getHost().equals(base.getHost())||!address.startsWith(root)||!path.endsWith(".html"))return;
    if(pages.size()>=256)pages.clear();
    pages.put(location,address);
   }catch(Exception invalidAddress){return;}
  }
  rows.add(new Row(address,name,display.equals("-")?name:display,kind,fragment));
 }

 static int weight(String term){switch(term){case "glb":case "gltf":return 7;case "texture":return 4;case "export":case "import":case "model":return 3;case "scene":return 1;default:return 2;}}
 static List<Row> select(List<Row> rows,String query){Set<String> terms=new HashSet<>(Arrays.asList(ResearchPolicy.fold(query).split("[^a-z0-9]+")));terms.removeAll(Arrays.asList("blender","godot","python","4","8","3","5","format","document","docs",""));if(terms.contains("glb")||terms.contains("gltf"))terms.addAll(Arrays.asList("model","export","import","scene"));
  Map<String,Row> best=new HashMap<>();Map<String,Integer> scores=new HashMap<>();
  int count=0;
  for(Row row:rows){if((count++&127)==0)ResearchStop059.check();Set<String> words=new HashSet<>(Arrays.asList(ResearchPolicy.fold(row.name+" "+row.label).split("[^a-z0-9]+")));int score=0;for(String term:terms)for(String w:words)if(w.equals(term)||(term.length()>=4&&w.startsWith(term))){score+=weight(term);break;}if(score<3)continue;if(row.url.contains("/classes/")||row.url.contains("/class_"))score-=5;if(row.kind.equals("std:doc"))score+=2;if(score<=0)continue;if(!scores.containsKey(row.url)||scores.get(row.url)<score){scores.put(row.url,score);best.put(row.url,row);}}
  List<Row> list=new ArrayList<>(best.values());list.sort((a,b)->{int cmp=Integer.compare(scores.get(b.url),scores.get(a.url));return cmp==0?a.url.compareTo(b.url):cmp;});return new ArrayList<>(list.subList(0,Math.min(2,list.size())));
 }
 static JSONObject search(String query)throws Exception{List<List<Row>> groups=new ArrayList<>();List<String> names=new ArrayList<>(),failed=new ArrayList<>();for(Root root:roots(query)){ResearchStop059.check();try{PublicWeb.Inventory raw=PublicWeb.readInventory(root.url);List<Row> parsed=parse(raw.root,raw.data);if(!parsed.isEmpty()&&raw.cacheSeconds>0)InventoryCache.put(root.url,raw.data,raw.cacheSeconds,System.nanoTime());List<Row> r=select(parsed,query);if(r.isEmpty())failed.add(root.name);else{groups.add(r);names.add(root.name);}}catch(ResearchStop059.Cancelled stop){throw stop;}catch(Exception e){failed.add(root.name);}}
  if(groups.isEmpty())throw new IOException("Nie znaleziono pasujących stron w dokumentacji");JSONArray links=new JSONArray();for(int i=0;i<2;i++)for(List<Row> group:groups)if(i<group.size()&&links.length()<5){Row row=group.get(i);links.put(new JSONObject().put("url",row.url).put("label",row.label).put("snippet",""));}
  return new JSONObject().put("scope","official_docs").put("provider","Oficjalne indeksy dokumentacji: "+String.join(", ",names)+(failed.isEmpty()?"":"; niedostępne: "+String.join(", ",failed))+" (nie cały internet)").put("links",links);
 }
}
