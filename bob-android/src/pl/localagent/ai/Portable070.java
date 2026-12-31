package pl.localagent.ai;
import java.io.*;import java.util.*;import java.nio.*;import java.nio.charset.*;import java.security.*;import javax.crypto.*;import javax.crypto.spec.SecretKeySpec;
/** Rebuilt portable integer JSON / host test HMAC; research only. */
final class Portable070{
 static final int CAP=49152;static final String FORMAT="bob-checkpoint-auth/1";
 static Map<String,Object> obj(Object x){if(!(x instanceof Map))throw new IllegalArgumentException("object");@SuppressWarnings("unchecked") Map<String,Object> m=(Map<String,Object>)x;return m;}
 static List<Object> arr(Object x){if(!(x instanceof List))throw new IllegalArgumentException("array");@SuppressWarnings("unchecked") List<Object> a=(List<Object>)x;return a;}
 static Map<String,Object> map(Object... p){Map<String,Object> m=new LinkedHashMap<>();for(int i=0;i<p.length;i+=2)m.put((String)p[i],p[i+1]);return m;}
 static String s(Map<String,Object> m,String k){Object x=m.get(k);if(!(x instanceof String))throw new IllegalArgumentException(k);return (String)x;}
 static long n(Object x){if(!(x instanceof Long||x instanceof Integer))throw new IllegalArgumentException("integer");return ((Number)x).longValue();}
 static long n(Map<String,Object> m,String k){return n(m.get(k));}
 static boolean keys(Map<String,Object> m,String... ks){return m.keySet().equals(new HashSet<>(Arrays.asList(ks)));}
 static boolean one(Object x,String... vals){return x instanceof String&&Arrays.asList(vals).contains(x);}
 static boolean sha(Object x){return x instanceof String&&((String)x).matches("[a-f0-9]{64}");}
 static byte[] utf8(String s)throws Exception{ByteBuffer b=StandardCharsets.UTF_8.newEncoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).encode(CharBuffer.wrap(s));byte[] x=new byte[b.remaining()];b.get(x);return x;}
 static String decode(byte[] x)throws Exception{if(x.length>CAP)throw new IOException("JSON bound");return StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(x)).toString();}
 static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte x:b){int n=x&255;s.append("0123456789abcdef".charAt(n>>>4));s.append("0123456789abcdef".charAt(n&15));}return s.toString();}
 static byte[] unhex(String s){if(!sha(s))throw new IllegalArgumentException("digest");byte[] b=new byte[32];for(int i=0;i<32;i++)b[i]=(byte)Integer.parseInt(s.substring(i*2,i*2+2),16);return b;}
 static String digestBytes(byte[] b)throws Exception{return hex(MessageDigest.getInstance("SHA-256").digest(b));}
 static String digest(Object x)throws Exception{return digestBytes(utf8(canonical(x)));}
 static boolean same(Object x,Object y)throws Exception{return canonical(x).equals(canonical(y));}
 static Map<String,Object> copy(Object x)throws Exception{return obj(parse(canonical(x)));}
 static int compare(String a,String b){int i=0,j=0;while(i<a.length()&&j<b.length()){int x=a.codePointAt(i),y=b.codePointAt(j);if(x!=y)return x<y?-1:1;i+=Character.charCount(x);j+=Character.charCount(y);}return i==a.length()?(j==b.length()?0:-1):1;}
 static void validString(String s){for(int i=0;i<s.length();i++){char c=s.charAt(i);if(Character.isHighSurrogate(c)){if(i+1>=s.length()||!Character.isLowSurrogate(s.charAt(i+1)))throw new IllegalArgumentException("surrogate");i++;}else if(Character.isLowSurrogate(c))throw new IllegalArgumentException("surrogate");}}
 static void quote(String s,StringBuilder b){validString(s);b.append('"');for(int i=0;i<s.length();i++){char c=s.charAt(i);switch(c){case '"':b.append("\\\"");break;case '\\':b.append("\\\\");break;case '\n':b.append("\\n");break;case '\r':b.append("\\r");break;case '\t':b.append("\\t");break;case '\b':b.append("\\b");break;case '\f':b.append("\\f");break;default:if(c<32)b.append(String.format(Locale.ROOT,"\\u%04x",(int)c));else b.append(c);}}b.append('"');}
 static void write(Object x,StringBuilder b,int d)throws Exception{
  if(d>32||b.length()>CAP)throw new IOException("complexity");if(x==null){b.append("null");return;}if(x instanceof Boolean){b.append(x);return;}if(x instanceof String){quote((String)x,b);return;}if(x instanceof Long||x instanceof Integer){b.append(n(x));return;}
  if(x instanceof List){b.append('[');boolean first=true;for(Object v:arr(x)){if(!first)b.append(',');first=false;write(v,b,d+1);}b.append(']');return;}
  if(x instanceof Map){Map<String,Object> m=obj(x);List<String> ks=new ArrayList<>(m.keySet());Collections.sort(ks,Portable070::compare);b.append('{');boolean first=true;for(String k:ks){if(!first)b.append(',');first=false;quote(k,b);b.append(':');write(m.get(k),b,d+1);}b.append('}');return;}throw new IOException("nonportable value");
 }
 static String canonical(Object v)throws Exception{StringBuilder b=new StringBuilder();write(v,b,0);String x=b.toString();if(utf8(x).length>CAP)throw new IOException("JSON bound");return x;}
 static boolean bounded(Object v,int max){try{return utf8(canonical(v)).length<=max;}catch(Exception e){return false;}}
 static Object parse(String raw)throws Exception{if(utf8(raw).length>CAP)throw new IOException("bound");Parser p=new Parser(raw);Object x=p.value(0);p.ws();if(p.i!=raw.length())throw new IOException("trailing");return x;}
 static final class Parser{
  final String x;int i,items;Parser(String x){this.x=x;}
  void ws(){while(i<x.length()&&" \t\r\n".indexOf(x.charAt(i))>=0)i++;}
  boolean accept(char c){ws();if(i<x.length()&&x.charAt(i)==c){i++;return true;}return false;}
  void need(char c)throws IOException{if(!accept(c))throw new IOException("token");}
  Object value(int d)throws Exception{
   if(d>32||++items>8192)throw new IOException("complexity");ws();if(i>=x.length())throw new IOException("missing");char c=x.charAt(i);
   if(c=='"')return str();if(c=='{'){i++;Map<String,Object> m=new LinkedHashMap<>();if(accept('}'))return m;do{ws();String k=str();need(':');if(m.containsKey(k))throw new IOException("duplicate key");m.put(k,value(d+1));}while(accept(','));need('}');return m;}
   if(c=='['){i++;List<Object> a=new ArrayList<>();if(accept(']'))return a;do{a.add(value(d+1));}while(accept(','));need(']');return a;}
   if(x.startsWith("true",i)){i+=4;return true;}if(x.startsWith("false",i)){i+=5;return false;}if(x.startsWith("null",i)){i+=4;return null;}
   int start=i;if(c=='-')i++;if(i>=x.length()||x.charAt(i)<'0'||x.charAt(i)>'9')throw new IOException("integer");if(x.charAt(i)=='0')i++;else while(i<x.length()&&x.charAt(i)>='0'&&x.charAt(i)<='9')i++;
   return Long.valueOf(x.substring(start,i));
  }
  String str()throws IOException{if(i>=x.length()||x.charAt(i++)!='"')throw new IOException("string");StringBuilder b=new StringBuilder();while(i<x.length()){char c=x.charAt(i++);if(c=='"'){String s=b.toString();validString(s);return s;}if(c<32)throw new IOException("control");if(c!='\\'){b.append(c);continue;}if(i>=x.length())throw new IOException("escape");char e=x.charAt(i++);switch(e){case '"':case '\\':case '/':b.append(e);break;case 'n':b.append('\n');break;case 'r':b.append('\r');break;case 't':b.append('\t');break;case 'b':b.append('\b');break;case 'f':b.append('\f');break;case 'u':if(i+4>x.length())throw new IOException("escape");int n=0;for(int z=0;z<4;z++){char q=x.charAt(i++);int a=q>='0'&&q<='9'?q-'0':q>='a'&&q<='f'?q-'a'+10:q>='A'&&q<='F'?q-'A'+10:-1;if(a<0)throw new IOException("escape");n=n*16+a;}b.append((char)n);break;default:throw new IOException("escape");}}throw new IOException("unterminated");}
 }
 interface MacProvider{byte[] sign(byte[] data)throws Exception;}
 static final class Auth{
  final MacProvider provider;final String domain;
  Auth(byte[] key){this(key,"BobAI/dependency-checkpoint070/1\u0000");}
  Auth(byte[] key,String domain){if(key.length!=32)throw new IllegalArgumentException("host key");SecretKeySpec secret=new SecretKeySpec(key,"HmacSHA256");this.provider=data->{Mac mac=Mac.getInstance("HmacSHA256");mac.init(secret);return mac.doFinal(data);};this.domain=domain;}
  Auth(MacProvider provider,String domain){if(provider==null||domain==null)throw new IllegalArgumentException("host key");this.provider=provider;this.domain=domain;}
  byte[] tag(Map<String,Object> p)throws Exception{byte[] b=provider.sign(utf8(domain+canonical(p)));if(b==null||b.length!=32)throw new IOException("HMAC unavailable");return b;}
  String seal(Map<String,Object> row)throws Exception{Map<String,Object> e=map("format",FORMAT,"payload",row);e.put("mac",hex(tag(e)));return canonical(e);}
  Map<String,Object> open(String raw)throws Exception{try{Map<String,Object> e=obj(parse(raw));if(!keys(e,"format","payload","mac")||!FORMAT.equals(e.get("format")))throw new IOException();Map<String,Object> row=obj(e.get("payload"));if(!MessageDigest.isEqual(unhex(s(e,"mac")),tag(map("format",FORMAT,"payload",row))))throw new IOException();return row;}catch(Exception e){throw new IOException("unauthenticated checkpoint",e);}}
 }
}
