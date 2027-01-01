package pl.localagent.ai;
import java.io.*;import java.util.*;import java.util.function.*;import java.security.SecureRandom;
import static pl.localagent.ai.Portable070.*;
/** Isolated current-local SAF metadata/selection gate for typed Markdown evidence.
 * No picker, no media widening, no route, no source changes or model authority. */
final class AnswerabilitySaf071{
 static final String AUTHORITY="com.android.externalstorage.documents",DIR="vnd.android.document/directory";
 static final int MAX_ROWS=2048,MAX_DEPTH=8;
 static final long VIRTUAL=512L; // DocumentsContract.Document.FLAG_VIRTUAL_DOCUMENT (native bridge independently checks).
 interface Tree{
  Root root()throws Exception; // actual currently selected, persisted-read-granted tree
  Node stat(String id)throws Exception;
  List<Node> children(String parentId)throws Exception; // complete, never partial/truncated
  boolean descendant(String parentId,String id)throws Exception;
  InputStream open(String id)throws Exception;
 }
 static final class Root{
  final String uri,authority,id;final boolean granted;final Node metadata;
  Root(String u,String a,String i,boolean g,Node m){uri=u;authority=a;id=i;granted=g;metadata=m;}
  String owner()throws Exception{if(!granted||uri==null||!uri.startsWith("content://"+AUTHORITY+"/tree/")||!AUTHORITY.equals(authority)||!rootId(id)||metadata==null||!id.equals(metadata.id)||!DIR.equals(metadata.mime)||!metadata.name.equals(id.substring(id.lastIndexOf('/')>=0?id.lastIndexOf('/')+1:"primary:".length()))||(metadata.flags&VIRTUAL)!=0)throw new IOException("root");return digest(map("authority",authority,"tree_uri",uri,"root_document_id",id));}
  String project()throws Exception{owner();return digestBytes(utf8(uri));}
 }
 static final class Node{
  final String id,name,mime;final long size,modified,flags;
  Node(String i,String n,String m,long s,long t,long f){id=i;name=n;mime=m;size=s;modified=t;flags=f;}
  Map<String,Object> value(){return map("id",id,"name",name,"mime",mime,"size",size,"modified",modified,"flags",flags);}
  boolean dir(){return DIR.equals(mime);}
 }
 static boolean segment(String n){if(!Answerability071.clean(n,180)||n.startsWith(".")||n.contains("/")||n.contains("\\")||n.contains(":")||GoalFlow068.autoPrivate(n))return false;String l=n.toLowerCase(Locale.ROOT);return !Arrays.asList("node_modules","venv","__pycache__").contains(l)&&!l.matches(".*(?:secret|credential|password|token|private_key).*");}
 static boolean rootId(String id){if(id==null||!id.startsWith("primary:")||id.length()>1024)return false;String path=id.substring(8);if(path.isEmpty())return false;for(String s:path.split("/",-1))if(!segment(s))return false;return true;}
 static boolean markdown(String n){return n.toLowerCase(Locale.ROOT).endsWith(".md");}
 static boolean mime(String n){return one(n,"text/plain","text/markdown","text/x-markdown");}
 static boolean sameNode(Node a,Node b)throws Exception{return a!=null&&b!=null&&same(a.value(),b.value());}
 static final class Inventory{
  final Root root;final String owner,project,sha;final Map<String,Node> rows;
  Inventory(Root r,Map<String,Node>m)throws Exception{root=r;owner=r.owner();project=r.project();rows=Collections.unmodifiableMap(new TreeMap<>(m));List<Object> all=new ArrayList<>();for(Map.Entry<String,Node> e:rows.entrySet())all.add(map("path",e.getKey(),"meta",e.getValue().value()));sha=digest(map("owner",owner,"eligible_markdown",all));}
 }
 static Inventory scan(Tree tree)throws Exception{
  Root r=tree.root();String owner=r.owner();Map<String,Node>rows=new TreeMap<>();Set<String> ids=new HashSet<>();ids.add(r.id);int[] visited={0};walk(tree,r.id,"",0,rows,ids,visited);
  if(!owner.equals(tree.root().owner()))throw new IOException("root changed");return new Inventory(r,rows);
 }
 static void walk(Tree t,String parent,String prefix,int depth,Map<String,Node>rows,Set<String>ids,int[] visited)throws Exception{
  if(depth>MAX_DEPTH)throw new IOException("depth cap");List<Node> children=t.children(parent);if(children==null||children.size()>MAX_ROWS)throw new IOException("incomplete inventory");Set<String> names=new HashSet<>();
  for(Node n:children){if(++visited[0]>MAX_ROWS||n==null||n.name==null||n.id==null||n.mime==null||!names.add(n.name.toLowerCase(Locale.ROOT)))throw new IOException("duplicate/incomplete child inventory");
   // Entire hidden/private/denied directory subtree is explicitly outside eligible scope.
   if(!segment(n.name)||!n.dir()&&!markdown(n.name))continue;
   if(!n.id.equals(parent+"/"+n.name)||!ids.add(n.id)||!t.descendant(parent,n.id))throw new IOException("child identity");
   String path=prefix+n.name;if(n.dir()){if((n.flags&VIRTUAL)!=0)throw new IOException("virtual directory");walk(t,n.id,path+"/",depth+1,rows,ids,visited);continue;}
   if(!markdown(n.name))continue;
   if(!Answerability071.path(path)||!mime(n.mime)||(n.flags&VIRTUAL)!=0||n.size<0||n.size>Answerability071.MAX_BYTES||n.modified<=0||!sameNode(n,t.stat(n.id)))throw new IOException("unverified markdown metadata");
   if(rows.put(path,n)!=null||rows.size()>Answerability071.MAX_FILES)throw new IOException("markdown cap");
  }
 }
 static final class Approval{
  final String token,context;final Inventory inventory;final long issued;Approval(String t,String c,Inventory i,long at){token=t;context=c;inventory=i;issued=at;}
 }
 static final class Bound{
  final Controller parent;final Inventory inventory;final List<String> selected;final String context,session;final Answerability071.Scope scope;
  Bound(Controller p,Inventory i,List<String>s,String c,String nonce){parent=p;inventory=i;selected=Collections.unmodifiableList(new ArrayList<>(s));context=c;session=nonce;
   scope=new Answerability071.Scope(i.project,i.owner,selected,true,new NativeReadPilot070.Source(){public boolean available(String path)throws Exception{return check(path)!=null;}public byte[] read(String path)throws Exception{return readExact(path);}},this::ownerCurrent);}
  void active()throws Exception{if(parent.active!=this||!context.equals(parent.context.current())||!inventory.owner.equals(parent.tree.root().owner()))throw new IOException("stale selection");}
  String ownerCurrent()throws Exception{active();Inventory live=scan(parent.tree);if(!inventory.sha.equals(live.sha))throw new IOException("inventory changed");active();return inventory.owner;}
  Node check(String path)throws Exception{active();if(!selected.contains(path)||!Answerability071.path(path))return null;Node n=inventory.rows.get(path);if(n==null||!parent.tree.descendant(inventory.root.id,n.id)||!sameNode(n,parent.tree.stat(n.id)))throw new IOException("source metadata changed");return n;}
  byte[] readExact(String path)throws Exception{Node n=check(path);if(n==null)throw new IOException("read not selected");byte[]raw;try(InputStream in=parent.tree.open(n.id)){if(in==null)throw new IOException("open");raw=ArtifactPhoto.readBounded(in,Answerability071.MAX_BYTES);}if(raw.length!=n.size||!sameNode(n,check(path)))throw new IOException("source changed");return raw;}
 }
 static final class Forget{
  final Answerability071.Index index;final String token,context,owner,raw;final long issued;Forget(Answerability071.Index i,String t,String c,String o,String r,long at){index=i;token=t;context=c;owner=o;raw=r;issued=at;}
 }
 static final class Controller{
  final Tree tree;final Answerability071.Owner context;final LongSupplier millis;private Approval pending;private Forget forgetting;volatile Bound active;
  Controller(Tree t,Answerability071.Owner c,LongSupplier m){tree=t;context=c;millis=m;}
  synchronized Map<String,Object> review(boolean explicit){pending=null;forgetting=null;if(!explicit)return null;try{String c=context.current();if(c==null||c.isEmpty())return null;Inventory i=scan(tree);if(!c.equals(context.current()))return null;byte[]n=new byte[16];new SecureRandom().nextBytes(n);String token=hex(n);pending=new Approval(token,c,i,millis.getAsLong());List<Object> paths=new ArrayList<>();for(Map.Entry<String,Node> e:i.rows.entrySet())paths.add(map("path",e.getKey(),"bytes",e.getValue().size));return map("status","advisory_only","token",token,"files",paths,"source_read",false,"execution_authority",false,"scope","eligible_current_project_markdown_only");}catch(Exception e){return null;}}
  synchronized Bound approve(String token,List<String> selected,boolean explicit){Approval p=pending;pending=null;forgetting=null;if(!explicit||p==null||selected==null)return null;try{long age=Math.subtractExact(millis.getAsLong(),p.issued);if(age<0||age>120000||!p.token.equals(token)||!p.context.equals(context.current())||selected.isEmpty()||selected.size()>Answerability071.MAX_FILES||new HashSet<>(selected).size()!=selected.size()||!p.inventory.rows.keySet().containsAll(selected))return null;Inventory live=scan(tree);if(!p.inventory.sha.equals(live.sha)||!p.context.equals(context.current()))return null;List<String> ordered=new ArrayList<>(selected);Collections.sort(ordered);Bound b=new Bound(this,live,ordered,p.context,token);active=b;return b;}catch(Exception e){return null;}}
  synchronized boolean revoke(Bound b,Answerability071.Index idx,boolean explicit){pending=null;forgetting=null;if(!explicit||b==null||active!=b)return false;try{
   b.active(); // current exact project/root grant; removal may outlive source disappearance.
   NativeReadPilot070.Source deny=new NativeReadPilot070.Source(){public boolean available(String p){return false;}public byte[] read(String p)throws Exception{throw new IOException("revoke only");}};
   Answerability071.Scope tombstone=new Answerability071.Scope(b.inventory.project,b.inventory.owner,b.selected,true,deny,()->{b.active();return b.inventory.owner;});
   return idx!=null&&idx.clear(tombstone,true);
  }catch(Exception e){return false;}finally{active=null;}}
  /** Owner-only forget of current project's authenticated metadata, including a
   * missing old document after restart. No old paths, no source scan/read. */
  synchronized Map<String,Object> reviewForget(Answerability071.Index idx,boolean explicit){pending=null;forgetting=null;if(!explicit||idx==null)return null;try{
   Root r=tree.root();String owner=r.owner(),ctx=context.current();if(ctx==null||ctx.isEmpty()||!idx.project.equals(r.project()))return null;String raw=idx.store.load();if(raw==null)return null;Map<String,Object> old=idx.open(raw);if(!owner.equals(old.get("owner"))||!"ready".equals(old.get("state"))||!ctx.equals(context.current())||!owner.equals(tree.root().owner()))return null;
   byte[]n=new byte[16];new SecureRandom().nextBytes(n);String token=hex(n);forgetting=new Forget(idx,token,ctx,owner,raw,millis.getAsLong());return map("status","confirm_forget_current_project_index","token",token,"stored_markdown_count",(long)arr(old.get("hashes")).size(),"source_read",false,"execution_authority",false);
  }catch(Exception e){return null;}}
  synchronized boolean confirmForget(String token,Answerability071.Index idx,boolean explicit){Forget p=forgetting;forgetting=null;pending=null;if(!explicit||p==null||idx!=p.index)return false;try{
   long age=Math.subtractExact(millis.getAsLong(),p.issued);Root r=tree.root();if(age<0||age>120000||!p.token.equals(token)||!p.context.equals(context.current())||!p.owner.equals(r.owner())||!idx.project.equals(r.project())||!p.raw.equals(idx.store.load()))return false;
   Map<String,Object>old=idx.open(p.raw);if(!p.owner.equals(old.get("owner"))||!"ready".equals(old.get("state")))return false;
   // Explicit current project only; no source access, no index-derived read scope.
   Map<String,Object> cleared=map("version",1L,"project",idx.project,"owner",p.owner,"manifest_sha",old.get("manifest_sha"),"state","revoked","hashes",new ArrayList<>(),"revision",Answerability071.revision());
   if(!p.context.equals(context.current())||!p.owner.equals(tree.root().owner()))return false;return idx.store.cas(p.raw,idx.auth.seal(cleared));
  }catch(Exception e){return false;}finally{active=null;}}
  synchronized void invalidate(){pending=null;forgetting=null;active=null;}
 }
}
