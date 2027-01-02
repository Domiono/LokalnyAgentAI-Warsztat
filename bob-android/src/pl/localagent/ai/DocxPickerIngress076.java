package pl.localagent.ai;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
/** Volatile single-result mailbox. A broker result is not a document grant by
 * itself. No restored request code can authorize an unmatched nonce. */
final class DocxPickerIngress076<T> {
 static final class Result<T>{final String nonce;final long generation;final int code;final T data;private Result(String n,long g,int c,T d){nonce=n;generation=g;code=c;data=d;}}
 private String nonce;private long generation;private Result<T> pending;
 static boolean matches(String a,String b){return a!=null&&b!=null&&a.matches("[0-9a-f]{64}")&&b.matches("[0-9a-f]{64}")&&MessageDigest.isEqual(a.getBytes(StandardCharsets.US_ASCII),b.getBytes(StandardCharsets.US_ASCII));}
 synchronized void issue(String n,long g){if(n==null||!n.matches("[0-9a-f]{64}")||g<0)throw new IllegalArgumentException();nonce=n;generation=g;pending=null;}
 synchronized boolean offer(String n,long g,int code,T data){if(g!=generation||!matches(n,nonce)||data==null||pending!=null)return false;pending=new Result<>(n,g,code,data);return true;}
 synchronized Result<T> take(long expected,boolean ready){if(!ready||expected!=generation||pending==null)return null;Result<T> r=pending;clear();return r;}
 synchronized void clear(){nonce=null;pending=null;generation=-1;}
}
