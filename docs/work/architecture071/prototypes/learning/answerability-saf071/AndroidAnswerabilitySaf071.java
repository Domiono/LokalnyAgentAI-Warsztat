package pl.localagent.ai;
import android.content.ContentResolver;import android.content.UriPermission;import android.database.Cursor;import android.net.Uri;import android.os.Bundle;import android.provider.DocumentsContract;import java.io.*;import java.util.*;import java.util.function.*;
/** Unmounted Android primary-storage SAF bridge. Existing app picker must supply
 * exact selected project tree, live grant/foreground state and explicit host UI. */
final class AndroidAnswerabilitySaf071 implements AnswerabilitySaf071.Tree{
 private final ContentResolver resolver;private final Uri tree;private final Supplier<Uri> selected;private final BooleanSupplier active;
 private static final String[] COLS={DocumentsContract.Document.COLUMN_DOCUMENT_ID,DocumentsContract.Document.COLUMN_DISPLAY_NAME,DocumentsContract.Document.COLUMN_MIME_TYPE,DocumentsContract.Document.COLUMN_SIZE,DocumentsContract.Document.COLUMN_LAST_MODIFIED,DocumentsContract.Document.COLUMN_FLAGS};
 AndroidAnswerabilitySaf071(ContentResolver resolver,Uri tree,Supplier<Uri> selected,BooleanSupplier active)throws IOException{if(resolver==null||tree==null||selected==null||active==null)throw new IOException("scope");this.resolver=resolver;this.tree=tree;this.selected=selected;this.active=active;rootId();}
 private String rootId()throws IOException{
  if(!active.getAsBoolean()||!tree.equals(selected.get())||!"content".equals(tree.getScheme())||!AnswerabilitySaf071.AUTHORITY.equals(tree.getAuthority())||tree.getQuery()!=null||tree.getFragment()!=null||!DocumentsContract.isTreeUri(tree)||tree.getPathSegments().size()!=2||!"tree".equals(tree.getPathSegments().get(0)))throw new IOException("current local SAF root");
  String id=DocumentsContract.getTreeDocumentId(tree);if(!AnswerabilitySaf071.rootId(id)||!tree.getPathSegments().get(1).equals(id))throw new IOException("local primary root");
  boolean granted=false;for(UriPermission p:resolver.getPersistedUriPermissions())if(tree.equals(p.getUri())&&p.isReadPermission()){granted=true;break;}if(!granted)throw new IOException("persisted read grant");return id;
 }
 private Uri uri(String id)throws Exception{String root=rootId();if(id==null||!(id.equals(root)||id.startsWith(root+"/"))||!AnswerabilitySaf071.rootId(id))throw new IOException("document outside root");Uri u=DocumentsContract.buildDocumentUriUsingTree(tree,id);if(!AnswerabilitySaf071.AUTHORITY.equals(u.getAuthority())||!id.equals(DocumentsContract.getDocumentId(u)))throw new IOException("document identity");return u;}
 private static void complete(Cursor c)throws IOException{if(c==null)throw new IOException("missing provider cursor");Bundle extras=c.getExtras();if(extras!=null&&(extras.getBoolean(DocumentsContract.EXTRA_LOADING,false)||extras.containsKey(DocumentsContract.EXTRA_ERROR)))throw new IOException("partial provider cursor");}
 private static AnswerabilitySaf071.Node row(Cursor c)throws IOException{
  int id=c.getColumnIndexOrThrow(COLS[0]),name=c.getColumnIndexOrThrow(COLS[1]),mime=c.getColumnIndexOrThrow(COLS[2]),size=c.getColumnIndexOrThrow(COLS[3]),mtime=c.getColumnIndexOrThrow(COLS[4]),flags=c.getColumnIndexOrThrow(COLS[5]);
  if(c.isNull(id)||c.isNull(name)||c.isNull(mime)||c.isNull(flags))throw new IOException("incomplete document metadata");long f=c.getLong(flags);
  if((f&DocumentsContract.Document.FLAG_VIRTUAL_DOCUMENT)!=0)f|=AnswerabilitySaf071.VIRTUAL;
  return new AnswerabilitySaf071.Node(c.getString(id),c.getString(name),c.getString(mime),c.isNull(size)?-1:c.getLong(size),c.isNull(mtime)?-1:c.getLong(mtime),f);
 }
 public AnswerabilitySaf071.Root root()throws Exception{String id=rootId();AnswerabilitySaf071.Node n=stat(id);if(!id.equals(rootId()))throw new IOException("root changed");return new AnswerabilitySaf071.Root(tree.toString(),tree.getAuthority(),id,true,n);}
 public AnswerabilitySaf071.Node stat(String id)throws Exception{
  Uri u=uri(id);AnswerabilitySaf071.Node n;try(Cursor c=resolver.query(u,COLS,null,null,null)){complete(c);if(!c.moveToFirst())throw new IOException("missing metadata");n=row(c);if(c.moveToNext()||!id.equals(n.id))throw new IOException("ambiguous document");complete(c);}uri(id);return n;
 }
 public List<AnswerabilitySaf071.Node> children(String parent)throws Exception{
  String root=rootId();Uri p=uri(parent);if(!AnswerabilitySaf071.DIR.equals(stat(parent).mime))throw new IOException("not directory");Uri children=DocumentsContract.buildChildDocumentsUriUsingTree(tree,DocumentsContract.getDocumentId(p));List<AnswerabilitySaf071.Node>out=new ArrayList<>();
  try(Cursor c=resolver.query(children,COLS,null,null,null)){complete(c);while(c.moveToNext()){if(out.size()>=AnswerabilitySaf071.MAX_ROWS)throw new IOException("inventory cap");out.add(row(c));}complete(c);}if(!root.equals(rootId()))throw new IOException("root changed");return out;
 }
 public boolean descendant(String parent,String id)throws Exception{
  if(!id.startsWith(parent+"/"))return false;Uri p=uri(parent),u=uri(id);boolean yes=DocumentsContract.isChildDocument(resolver,p,u);uri(id);return yes;
 }
 public InputStream open(String id)throws Exception{String root=rootId();AnswerabilitySaf071.Node n=stat(id);if(!descendant(root,id)||!AnswerabilitySaf071.markdown(n.name)||!AnswerabilitySaf071.mime(n.mime)||(n.flags&AnswerabilitySaf071.VIRTUAL)!=0||n.size<0||n.size>Answerability071.MAX_BYTES||n.modified<=0)throw new IOException("not local Markdown");InputStream in=resolver.openInputStream(uri(id));if(in==null)throw new IOException("read");try{uri(id);return in;}catch(Exception e){in.close();throw e;}}
}
