package pl.localagent.ai;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import org.json.*;
import pl.bob.docxviewer.DocxReader;
/** One explicitly invoked saved reviewed graph. All results transient; never execute supplied code. */
final class SavedDocumentRun079 {
 static final int CAP=DocumentFlow.SMALL_LIMIT;
 static final String HOLD="Nie potwierdziłem lokalnego odczytu. Niczego nie zapisano do rozmowy ani projektu.";
 static final String DIR="bob-saved-document079", MARK="owner.marker", TEMP="docx.tmp";
 static final Object SCRATCH_LOCK=new Object();private static boolean scratchLive;
 static final byte[] OWNER="Bob saved-document read-only scratch 079\n".getBytes(StandardCharsets.UTF_8);
 static void need(boolean b)throws IOException{if(!b)throw new IOException(HOLD);}
 static String hash(byte[] b)throws Exception{return hex(MessageDigest.getInstance("SHA-256").digest(b));}
 static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte v:b)s.append(String.format(Locale.ROOT,"%02x",v&255));return s.toString();}
 static boolean sha(String x){return x!=null&&x.matches("[a-f0-9]{64}");}
 static final class Scope {
  final String owner,history,archive,graph;
  Scope(String owner,String history,String archive,String exactGraph)throws Exception{need(sha(owner)&&sha(history)&&sha(archive)&&exactGraph!=null);this.owner=owner;this.history=history;this.archive=archive;this.graph=hash(exactGraph.getBytes(StandardCharsets.UTF_8));}
  boolean same(Scope o){return o!=null&&owner.equals(o.owner)&&history.equals(o.history)&&archive.equals(o.archive)&&graph.equals(o.graph);}
 }
 interface Current { Scope verify()throws Exception; boolean alive(); }
 interface Reader{void verify(Pick selected)throws Exception;InputStream open(Pick selected)throws Exception;}
 static boolean safeText(String s){if(s==null)return false;for(int i=0;i<s.length();){int cp=s.codePointAt(i),t=Character.getType(cp);if(t==Character.CONTROL||t==Character.FORMAT||t==Character.SURROGATE)return false;i+=Character.charCount(cp);}return true;}
 static boolean canonical(String id){
  if(!safeText(id)||!id.startsWith("primary:")||id.length()>1024||id.indexOf('\\')>=0||id.indexOf(0)>=0)return false;
  String tail=id.substring(8);for(String part:tail.split("/",-1))if(part.isEmpty()||part.equals(".")||part.equals("..")||part.contains(":"))return false;return true;
 }
 static final class Pick{
  final String slot,id,format,name,mime;final long size,modified;
  Pick(String slot,String id,String format,String name,String mime,long size,long modified)throws Exception{
   need(slot!=null&&slot.matches("[a-z][a-z0-9_]{0,20}")&&canonical(id)&&safeText(name)&&name.length()<=250&&!name.contains("/")&&!name.contains("\\")&&name.indexOf(0)<0&&mime!=null&&format!=null);
   String base=id.substring(id.lastIndexOf('/')>=0?id.lastIndexOf('/')+1:8);need(base.equals(name));
   need(("docx".equals(format)&&name.toLowerCase(Locale.ROOT).endsWith(".docx")&&"application/vnd.openxmlformats-officedocument.wordprocessingml.document".equals(mime))||
    ("text".equals(format)&&name.toLowerCase(Locale.ROOT).endsWith(".txt")&&"text/plain".equals(mime))||
    ("csv".equals(format)&&name.toLowerCase(Locale.ROOT).endsWith(".csv")&&("text/csv".equals(mime)||"text/comma-separated-values".equals(mime))));
   need(size>=0&&size<=("docx".equals(format)?DocxReader.FILE_LIMIT:CAP)&&modified>0);this.slot=slot;this.id=id;this.format=format;this.name=name;this.mime=mime;this.size=size;this.modified=modified;
  }
  boolean same(Pick p){return p!=null&&slot.equals(p.slot)&&id.equals(p.id)&&format.equals(p.format)&&name.equals(p.name)&&mime.equals(p.mime)&&size==p.size&&modified==p.modified;}
 }
 static final class InputEvidence{
  final String slot,id,sha;final long bytes;
  InputEvidence(Pick p,String sha,long bytes){slot=p.slot;id=p.id;this.sha=sha;this.bytes=bytes;}
 }
 static final class Output{
  final String label,preview,sha;Output(DocumentFlow.Result r)throws Exception{label=r.label;preview=r.preview;sha=hash(preview.getBytes(StandardCharsets.UTF_8));}
 }
 static final class Result{
  final List<InputEvidence> inputs;final List<Output> outputs;
  Result(List<InputEvidence> in,List<Output> out){inputs=Collections.unmodifiableList(new ArrayList<>(in));outputs=Collections.unmodifiableList(new ArrayList<>(out));}
 }
 /** Private app-cache subdirectory only; fail closed on unknown files, links or marker. */
 static final class Scratch {
  final Path root,dir,mark,tmp;private boolean live;
  Scratch(Path cache)throws Exception{
   root=cache.toRealPath();need(Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS)&&!Files.isSymbolicLink(cache)&&root.getParent()!=null);
   dir=root.resolve(DIR);mark=dir.resolve(MARK);tmp=dir.resolve(TEMP);
  }
  void create()throws Exception{
   synchronized(SCRATCH_LOCK){need(!scratchLive);Files.createDirectory(dir);Files.write(mark,OWNER,StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE);scratchLive=true;live=true;}
  }
  boolean exists(Path p){return Files.exists(p,LinkOption.NOFOLLOW_LINKS);}
  void verify()throws Exception{
   need(Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS)&&!Files.isSymbolicLink(dir)&&dir.toRealPath().equals(dir)&&Files.isRegularFile(mark,LinkOption.NOFOLLOW_LINKS)&&Files.size(mark)==OWNER.length&&Arrays.equals(Files.readAllBytes(mark),OWNER));
   try(DirectoryStream<Path> ds=Files.newDirectoryStream(dir)){for(Path x:ds){need(x.equals(mark)||x.equals(tmp));need(Files.isRegularFile(x,LinkOption.NOFOLLOW_LINKS)&&!Files.isSymbolicLink(x));}}
  }
  private void clearOwned()throws Exception{
   if(!exists(dir))return;verify();if(exists(tmp))Files.delete(tmp);Files.delete(mark);Files.delete(dir);need(!exists(dir));
  }
  void clearStartup()throws Exception{synchronized(SCRATCH_LOCK){need(!scratchLive);clearOwned();}}
  void release()throws Exception{synchronized(SCRATCH_LOCK){need(live&&scratchLive);try{clearOwned();}finally{live=false;scratchLive=false;}}}
  void beforeCopy()throws Exception{verify();need(!exists(tmp));}
  void afterCopy()throws Exception{verify();Files.delete(tmp);need(!exists(tmp));}
 }
 static final class Session{
  private final Scope expected;private final String exact;
  private final Current current;private final DocumentFlow.Spec spec;
  private volatile boolean cancelled;private boolean consumed;
  Session(Scope scope,String graph,Current check,boolean explicit)throws Exception{
   need(explicit&&scope!=null&&check!=null&&scope.graph.equals(hash(graph.getBytes(StandardCharsets.UTF_8))));expected=scope;exact=graph;current=check;verify();spec=DocumentFlow.compile(new JSONObject(exact));
  }
  List<JSONObject> inputs()throws Exception{List<JSONObject> o=new ArrayList<>();for(JSONObject n:spec.inputs)o.add(new JSONObject(n.toString()));return Collections.unmodifiableList(o);}
  void cancel(){cancelled=true;}
  void alive()throws Exception{need(!cancelled&&current.alive()&&!Thread.currentThread().isInterrupted());}
  void verify()throws Exception{alive();need(expected.same(current.verify()));alive();}
  synchronized void claim(boolean explicit)throws Exception{need(explicit&&!consumed);consumed=true;verify();}
  private String read(Pick p,Reader reader,Scratch scratch,List<InputEvidence> evidence)throws Exception{
   verify();reader.verify(p);verify();MessageDigest digest=MessageDigest.getInstance("SHA-256");long n=0;boolean doc="docx".equals(p.format);String text;
   if(doc){need(scratch!=null);scratch.beforeCopy();}
   ByteArrayOutputStream mem=doc?null:new ByteArrayOutputStream();boolean temp=false;
   try{
    if(doc)temp=true;
    try(InputStream in=reader.open(p);OutputStream out=doc?Files.newOutputStream(scratch.tmp,StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE):mem){
     need(in!=null);byte[] b=new byte[8192];long limit=doc?DocxReader.FILE_LIMIT:CAP;
     while(true){alive();int k=in.read(b);if(k==-1)break;need(k>0&&k<=limit-n);digest.update(b,0,k);out.write(b,0,k);n+=k;}
    }
    need(n==p.size);verify();reader.verify(p);verify();text=doc?DocxReader.extract(scratch.tmp.toFile()):DocumentFlow.decode(new ByteArrayInputStream(mem.toByteArray()));
    verify();reader.verify(p);verify();evidence.add(new InputEvidence(p,hex(digest.digest()),n));return text;
   }finally{if(temp&&scratch.exists(scratch.tmp))scratch.afterCopy();}
  }
  Result run(Map<String,Pick> selected,Reader reader,Path cache,boolean explicit)throws Exception{
   claim(explicit);need(selected!=null&&reader!=null&&selected.size()==spec.inputs.size());Map<String,Pick> picks=new LinkedHashMap<>();Set<String> ids=new HashSet<>();boolean doc=false;
   for(JSONObject node:spec.inputs){String slot=node.getString("id"),fmt=node.getString("format");Pick p=selected.get(slot);need(p!=null&&slot.equals(p.slot)&&fmt.equals(p.format)&&ids.add(p.id.toLowerCase(Locale.ROOT)));picks.put(slot,p);doc|="docx".equals(fmt);}
   Scratch scratch=doc?new Scratch(cache):null;boolean owned=false;List<InputEvidence> receipts=new ArrayList<>();
   try{
    verify();for(Pick p:picks.values()){reader.verify(p);verify();}if(scratch!=null){scratch.create();owned=true;}
    List<Output> outputs=new ArrayList<>();long total=0;for(DocumentFlow.Result r:DocumentFlow.run(spec,n->read(picks.get(n.getString("id")),reader,scratch,receipts))){
     total+=r.preview.getBytes(StandardCharsets.UTF_8).length;need(total<=2*1024*1024);outputs.add(new Output(r));}
    verify();need(receipts.size()==picks.size()&&outputs.size()==spec.graph.getJSONArray("outputs").length());return new Result(receipts,outputs);
   }finally{if(owned)scratch.release();}
  }
 }
}
