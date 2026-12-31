import java.security.*;
import java.util.*;
import java.io.IOException;
/** Rebuilt HOLD lifecycle gate. Host must verify visible signed row and source. */
final class FlowGrant{
 static String sha(byte[] b)throws Exception{StringBuilder s=new StringBuilder();for(byte x:MessageDigest.getInstance("SHA-256").digest(b))s.append(String.format(Locale.ROOT,"%02x",x&255));return s.toString();}
 static final class Scope{
  final String project,row,incarnation,source,archive;final long epoch;
  Scope(String p,String r,String i,String s,String a,long e){for(String x:new String[]{p,r,i,s,a})if(x==null||!x.matches("[0-9a-f]{64}"))throw new IllegalArgumentException();if(e<0)throw new IllegalArgumentException();project=p;row=r;incarnation=i;source=s;archive=a;epoch=e;}
  boolean same(Scope o){return o!=null&&project.equals(o.project)&&row.equals(o.row)&&incarnation.equals(o.incarnation)&&source.equals(o.source)&&archive.equals(o.archive)&&epoch==o.epoch;}
 }
 static final class Grant{
  private final Scope scope;private final String action;private final long issued;
  private Grant(Scope s,String a,long t){scope=s;action=a;issued=t;}
 }
 private Grant pending;
 synchronized Grant begin(Scope s,String action,long now,boolean explicit,boolean verified)throws IOException{
  pending=null;if(!explicit||!verified||s==null||now<0||!Arrays.asList("preview","export_html","export_zip").contains(action))throw new IOException("No authority");
  pending=new Grant(s,action,now);return pending;
 }
 synchronized void cancel(){pending=null;}
 synchronized byte[] consume(Grant supplied,Scope current,String action,long now,boolean verified,boolean latest,byte[] source,byte[] archive)throws Exception{
  Grant g=pending;pending=null;
  if(g==null||g!=supplied||!g.action.equals(action)||!g.scope.same(current)||!verified||("preview".equals(action)&&!latest)||now<g.issued||now-g.issued>30000||source==null||archive==null||source.length<1||source.length>20000||archive.length<1||archive.length>30000)throw new IOException("Scope or lifecycle drift");
  if(!g.scope.source.equals(sha(source))||!g.scope.archive.equals(sha(archive)))throw new IOException("Changed bytes");
  return ("export_zip".equals(action)?archive:source).clone();
 }
}
