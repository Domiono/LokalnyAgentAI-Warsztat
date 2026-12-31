package pl.localagent.ai;
import java.util.*;import java.util.regex.*;import java.util.zip.*;import java.io.*;import java.nio.*;import java.nio.charset.*;import java.text.Normalizer;import org.json.*;
/** Exact local ZIP backup of user-authorized paths, no scan or extraction. */
final class LocalBundle069{
 static final int CAP=4*1024*1024,FILE_CAP=2*1024*1024,ZIP_CAP=CAP+65536;
 static final String KEY="local_bundle069";
 static final String HOLD="Nie potwierdziłem dokładnego lokalnego zakresu kopii ZIP. Wskaż 1–6 dostępnych plików lub zakończ ich sprawdzanie. Nie tworzę kopii całego folderu, nie usuwam ani nie wysyłam plików.";
 static final String BAD="Nie potwierdziłem bezpiecznego odczytu wszystkich wskazanych plików lub zawartości ZIP. Nie udostępniam częściowej kopii.";
 static final Set<String> EXT=new HashSet<>(Arrays.asList(".cfg",".css",".csv",".docx",".gd",".glb",".gltf",".godot",".html",".ini",".jpeg",".jpg",".js",".json",".md",".obj",".pdf",".png",".py",".tres",".ts",".tscn",".txt",".wav",".webp",".xlsx",".xml",".zip"));
 static final Set<String> TEXT=new HashSet<>(Arrays.asList(".cfg",".css",".csv",".gd",".gltf",".godot",".html",".ini",".js",".json",".md",".obj",".py",".tres",".ts",".tscn",".txt",".xml"));
 static final Pattern PRIVATE=Pattern.compile("hasl|kod[yi]?[_ .-]*dostep|klucz[_ .-]*prywatn|dane[_ .-]*logowania|secret|credential|password|token|private[_ .-]*key|api[_ .-]*key|id[_ .-]*rsa|keystore|certificat");
 static final Pattern PART=Pattern.compile("[A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż_ -][A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż_ .-]{0,119}");
 static final Pattern CONTEXT=Pattern.compile("(?:(?:a |to |teraz |prosze )?(?:spakuj|zapakuj|skompresuj) (?:tylko )?(?:te|sprawdzone|te sprawdzone|poprzednio sprawdzone) pliki(?: (?:do|w) zip)?|(?:a |to |teraz |prosze )?(?:zrob|przygotuj|utworz) (?:mi )?(?:kopie zapasowa|archiwum zip|kopie zip) (?:tych|sprawdzonych|tych sprawdzonych|poprzednio sprawdzonych) plikow)");
 static final Pattern LEAD=Pattern.compile("^(?:(?:a |to |teraz |prosze )?(?:spakuj|zapakuj|skompresuj)\\b|(?:a |to |teraz |prosze )?(?:zrob|przygotuj|utworz) (?:mi )?(?:kopie zapasowa|archiwum zip|kopie zip)\\b)");
 static final Pattern FILE_HEAD=Pattern.compile("(?iu)^(?:a |to |teraz |proszę |prosze )?(?:(?:spakuj|zapakuj|skompresuj) (?:tylko )?|(?:zrób|zrob|przygotuj|utwórz|utworz) (?:mi )?(?:kopię zapasową|kopie zapasowa|archiwum ZIP|kopię ZIP|kopie ZIP) (?:z )?)(?:pliki? )?");
 static final Pattern TOKEN=Pattern.compile("(?:\"([^\"\\r\\n]{1,160})\"|„([^”\\r\\n]{1,160})”|([A-Za-z0-9_./-]{1,160}))");
 static final Pattern JOIN=Pattern.compile("(?iu)\\s*(?:,\\s*|\\s+(?:i|oraz)\\s+)");
 static final Pattern HEX=Pattern.compile("[a-f0-9]{64}");
 static String ext(String p){return p==null||p.lastIndexOf('.')<0?"":p.substring(p.lastIndexOf('.')).toLowerCase(Locale.ROOT);}
 static String foldPath(String p){return Normalizer.normalize(p,Normalizer.Form.NFC).toLowerCase(Locale.ROOT);}
 static boolean validPath(String p){
  if(p==null||p.isEmpty()||p.length()>160||!EXT.contains(ext(p))||PersonalMemory.sensitive(p)||!ProjectReadPolicy.scrub(p).equals(p)||PRIVATE.matcher(NaturalChat.fold(p)).find())return false;
  String[] parts=p.split("/",-1);if(parts.length>6)return false;
  for(String x:parts){String lower=x.toLowerCase(Locale.ROOT);if(!PART.matcher(x).matches()||!x.equals(x.trim())||x.startsWith(".")||x.endsWith(".")||Arrays.asList("node_modules","venv","__pycache__").contains(lower)||x.matches("(?i)(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\\..*)?"))return false;}
  return true;
 }
 static boolean exact(List<String> p){if(p==null||p.isEmpty()||p.size()>6)return false;Set<String> seen=new HashSet<>();for(String path:p)if(!validPath(path)||!seen.add(foldPath(path)))return false;return true;}
 static final class Request{String mode;List<String> paths;Request(String m,List<String> p){mode=m;paths=p;}}
 static Request request(String text){
  if(text==null||text.length()>800)return null;String raw=text.trim().replaceFirst("[ .!?]+$",""),t=GoalFlow068.norm(raw);
  if(!LEAD.matcher(t).find())return null;
  if(!t.contains("zip")&&!t.contains("kopie zapasowa")&&!CONTEXT.matcher(t).lookingAt()&&!Pattern.compile("\\.[a-z0-9]{2,5}(?:$|[ ,”\"])").matcher(t).find())return null;
  if(PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text))return new Request("hold",null);
  // Preserve the established exact PBR RGB pack operation.
  if(PbrPack057.request(text)!=null)return null;
  if(CONTEXT.matcher(t).matches())return new Request("context",null);
  Matcher head=FILE_HEAD.matcher(raw);if(!head.find())return new Request("hold",null);
  String body=raw.substring(head.end()).replaceFirst("(?iu) (?:do|w) ZIP$","");List<String> out=new ArrayList<>();int pos=0;
  while(pos<body.length()){
   Matcher token=TOKEN.matcher(body);token.region(pos,body.length());if(!token.lookingAt())return new Request("hold",null);
   String p=token.group(1)!=null?token.group(1):token.group(2)!=null?token.group(2):token.group(3);out.add(p);pos=token.end();if(pos==body.length())break;
   Matcher join=JOIN.matcher(body);join.region(pos,body.length());if(!join.lookingAt())return new Request("hold",null);pos=join.end();if(pos==body.length())return new Request("hold",null);
  }
  return exact(out)?new Request("paths",out):new Request("hold",null);
 }
 static List<String> contextPaths(JSONArray h,JSONObject a,GoalFlow068.Host host){
  if(a==null||!host.project.equals(a.optString("project")))return null;
  GoalFlow068.Evidence e=null;
  if(a.optBoolean("goal_flow068")&&"done".equals(a.optString("phase068")))e=GoalFlow068.savedEvidence(h,new GoalFlow068.Action("",a),host);
  else if(GoalSelectiveRecheck069.KEY.equals(a.optString("kind")))e=GoalSelectiveRecheck069.evidence(h,a,host);
  if(e==null||e.steps.size()!=e.reports.size())return null;Set<String> p=new LinkedHashSet<>();for(GoalFlow068.Step s:e.steps)p.add(s.path);
  List<String> out=new ArrayList<>(p);return exact(out)?out:null;
 }
 interface Reader{byte[] read(String path)throws Exception;}
 static final class Result{byte[] bytes;JSONObject anchor;Result(byte[] b,JSONObject a){bytes=b;anchor=a;}}
 static void checkText(String path,byte[] raw)throws Exception{
  if(TEXT.contains(ext(path))){String text=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString();if(PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text)||text.indexOf(0)>=0)throw new IOException(BAD);}
 }
 static boolean metadata(JSONObject a){
  try{
   if(a==null||a.length()!=5||!KEY.equals(a.optString("kind")))return false;
   for(String k:Arrays.asList("project","request_sha","archive_sha"))if(!HEX.matcher(a.getString(k)).matches())return false;
   JSONArray es=a.getJSONArray("entries");List<String> paths=new ArrayList<>();long total=0;
   for(int i=0;i<es.length();i++){JSONObject e=es.getJSONObject(i);if(e.length()!=3||!(e.opt("size") instanceof Integer)||e.getInt("size")<0||e.getInt("size")>FILE_CAP||!HEX.matcher(e.getString("sha")).matches())return false;paths.add(e.getString("path"));total+=e.getInt("size");}
   return total<=CAP&&exact(paths);
  }catch(Exception e){return false;}
 }
 static boolean central(byte[] raw,JSONArray es)throws Exception{
  int end=raw.length-22;if(end<0||!ZipMetadata056.sig(raw,end,5,6)||ZipMetadata056.u16(raw,end+20)!=0||ZipMetadata056.u16(raw,end+4)!=0||ZipMetadata056.u16(raw,end+6)!=0||ZipMetadata056.u16(raw,end+8)!=es.length()||ZipMetadata056.u16(raw,end+10)!=es.length())return false;
  long offset=ZipMetadata056.u32(raw,end+16),size=ZipMetadata056.u32(raw,end+12);if(offset+size!=end||offset<30||offset>Integer.MAX_VALUE||!ZipMetadata056.sig(raw,0,3,4))return false;
  int p=(int)offset;
  for(int i=0;i<es.length();i++){
   JSONObject e=es.getJSONObject(i);if(p+46>end||!ZipMetadata056.sig(raw,p,1,2))return false;
   int made=ZipMetadata056.u16(raw,p+4),flags=ZipMetadata056.u16(raw,p+8),method=ZipMetadata056.u16(raw,p+10),nl=ZipMetadata056.u16(raw,p+28),xl=ZipMetadata056.u16(raw,p+30),cl=ZipMetadata056.u16(raw,p+32),disk=ZipMetadata056.u16(raw,p+34);
   long c=ZipMetadata056.u32(raw,p+20),u=ZipMetadata056.u32(raw,p+24),external=ZipMetadata056.u32(raw,p+38),local=ZipMetadata056.u32(raw,p+42);
   int endEntry=p+46+nl+xl+cl;if(nl<1||endEntry>end||disk!=0||method!=0||(flags&~0x800)!=0||c!=e.getInt("size")||u!=c||local>=offset||i==0&&local!=0)return false;
   if((made>>8)==3&&((external>>16)&0xf000)!=0&&((external>>16)&0xf000)!=0x8000)return false;
   String name=((flags&0x800)!=0?StandardCharsets.UTF_8:StandardCharsets.US_ASCII).newDecoder().decode(ByteBuffer.wrap(raw,p+46,nl)).toString();if(!e.getString("path").equals(name))return false;p=endEntry;
  }return p==end;
 }
 static boolean validArchive(byte[] raw,JSONObject a){
  try{
   if(!metadata(a)||raw==null||raw.length<22||raw.length>ZIP_CAP||!ArtifactPhoto.sha(raw).equals(a.optString("archive_sha")))return false;
   JSONArray es=a.getJSONArray("entries");if(!central(raw,es))return false;
   try(ZipInputStream in=new ZipInputStream(new ByteArrayInputStream(raw))){
    for(int i=0;i<es.length();i++){
     JSONObject m=es.getJSONObject(i);ZipEntry e=in.getNextEntry();if(e==null||e.isDirectory()||e.getMethod()!=ZipEntry.STORED||!m.getString("path").equals(e.getName()))return false;
     byte[] b=ArtifactPhoto.readBounded(in,FILE_CAP);if(b.length!=m.getInt("size")||!ArtifactPhoto.sha(b).equals(m.getString("sha")))return false;in.closeEntry();
    }if(in.getNextEntry()!=null)return false;
   }return true;
  }catch(Exception e){return false;}
 }
 static Result pack(String project,String requestSha,List<String> paths,Reader reader)throws Exception{
  if(!exact(paths))throw new IOException(HOLD);
  ByteArrayOutputStream out=new ByteArrayOutputStream();JSONArray es=new JSONArray();long total=0;
  try(ZipOutputStream zip=new ZipOutputStream(out)){
   for(String path:paths){byte[] raw=reader.read(path);if(raw==null||raw.length>FILE_CAP||(total+=raw.length)>CAP)throw new IOException(BAD);checkText(path,raw);
    es.put(new JSONObject().put("path",path).put("size",raw.length).put("sha",ArtifactPhoto.sha(raw)));
    ZipEntry item=new ZipEntry(path);item.setTime(315532800000L);item.setMethod(ZipEntry.STORED);item.setSize(raw.length);item.setCompressedSize(raw.length);CRC32 crc=new CRC32();crc.update(raw);item.setCrc(crc.getValue());zip.putNextEntry(item);zip.write(raw);zip.closeEntry();
   }
  }
  byte[] bytes=out.toByteArray();JSONObject a=new JSONObject().put("kind",KEY).put("project",project).put("request_sha",requestSha).put("entries",es).put("archive_sha",ArtifactPhoto.sha(bytes));
  if(!validArchive(bytes,a))throw new IOException(BAD);return new Result(bytes,a);
 }
 static String report(JSONObject a)throws Exception{
  JSONArray es=a.getJSONArray("entries");long total=0;List<String> lines=new ArrayList<>();
  for(int i=0;i<es.length();i++){JSONObject e=es.getJSONObject(i);total+=e.getInt("size");lines.add("• "+e.getString("path")+" ("+e.getInt("size")+" B), SHA-256: "+e.getString("sha"));}
  return "Przygotowałem lokalną kopię ZIP: "+es.length()+" plików, "+total+" B danych. Zweryfikowałem bajty i SHA-256 każdego odczytanego pliku.\n"+String.join("\n",lines)+"\nSHA-256 całego ZIP: "+a.getString("archive_sha")+". To kopia z wykonanych odczytów, nie pełna kopia projektu. Oryginałów nie zmieniłem. Zapisz plik poniżej; niczego nie wysłałem.";
 }
}
