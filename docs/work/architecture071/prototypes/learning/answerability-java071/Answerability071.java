package pl.localagent.ai;
import java.io.*;import java.util.*;import java.util.function.*;import java.nio.*;import java.nio.charset.*;import java.math.*;import java.time.*;import java.util.regex.*;import java.security.SecureRandom;
import static pl.localagent.ai.Portable070.*;
/** Isolated structured-document evidence only. No UI, tool, model, or answer authority. */
final class Answerability071{
 static final String DOMAIN="BobAI/structured-evidence-manifest071/1\u0000";
 static final int MAX_FILES=24,MAX_BYTES=128*1024,MAX_SECTIONS=128;
 static String revision(){byte[]x=new byte[16];new SecureRandom().nextBytes(x);return hex(x);}
 interface Owner{String current()throws Exception;}
 static boolean ws(int c){return Character.isWhitespace(c)||Character.isSpaceChar(c);}
 static String strip(String s){int a=0,b=s.length();while(a<b&&ws(s.codePointAt(a)))a+=Character.charCount(s.codePointAt(a));while(b>a&&ws(s.codePointBefore(b)))b-=Character.charCount(s.codePointBefore(b));return s.substring(a,b);}
 static boolean clean(String x,int cap){if(x==null||x.isEmpty()||x.codePointCount(0,x.length())>cap||!x.equals(strip(x))||PersonalMemory.sensitive(x)||!ProjectReadPolicy.scrub(x).equals(x))return false;for(int c:x.codePoints().toArray()){int t=Character.getType(c);if(t==Character.CONTROL||t==Character.FORMAT||t==Character.SURROGATE)return false;}return true;}
 static boolean path(String p){if(!clean(p,240)||!p.toLowerCase(Locale.ROOT).endsWith(".md")||p.contains(":")||p.contains("\\")||GoalFlow068.autoPrivate(p))return false;for(String part:p.split("/",-1))if(part.isEmpty()||part.startsWith("."))return false;return true;}
 static final class Scope{
  final String project,owner;final List<String> paths;final boolean authorized;final NativeReadPilot070.Source source;final Owner current;
  Scope(String project,String owner,List<String>paths,boolean authorized,NativeReadPilot070.Source source,Owner current){this.project=project;this.owner=owner;this.paths=Collections.unmodifiableList(new ArrayList<>(paths));this.authorized=authorized;this.source=source;this.current=current;}
  String identity()throws Exception{if(!authorized||!sha(project)||!sha(owner)||source==null||current==null||!owner.equals(current.current())||paths.isEmpty()||paths.size()>MAX_FILES||new HashSet<>(paths).size()!=paths.size())throw new IOException("scope");for(String p:paths)if(!path(p))throw new IOException("path");return digest(map("project",project,"owner",owner,"manifest",new ArrayList<>(paths)));}
  byte[] read(String p)throws Exception{if(!paths.contains(p)||!source.available(p))throw new IOException("scope");byte[]raw=source.read(p);if(raw==null||raw.length>MAX_BYTES||!source.available(p))throw new IOException("source");String text=decodeText(raw);if(text.indexOf(0)>=0)throw new IOException("binary");return raw;}
 }
 static final class Field{
  final String subject,aspect,kind,unit;Field(String s,String a,String k,String u){subject=s;aspect=a;kind=k;unit=u;}
  boolean valid(){return clean(subject,160)&&clean(aspect,120)&&!aspect.contains(":")&&one(kind,"numeric","text","date")&&("numeric".equals(kind)?clean(unit,24):"".equals(unit));}
  Map<String,Object> value(){return map("subject",subject,"aspect",aspect,"kind",kind,"unit",unit);}
 }
 static String decodeText(byte[]raw)throws Exception{return StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw)).toString();}
 static final Pattern HEAD=Pattern.compile("#{1,6}[ \\t]+(.{1,160})"),FIELD=Pattern.compile("(?:[-*][ \\t]+)?([^:\\r\\n]{1,120}):[ \\t]*(.{1,256})"),FENCE=Pattern.compile("(`{3,}|~{3,})(.*)");
 static final class Line{final int number,start;final String text;Line(int n,int s,String t){number=n;start=s;text=t;}}
 static List<Line> lines(byte[]raw)throws Exception{List<Line>out=new ArrayList<>();int start=0,num=1;for(int i=0;i<raw.length;i++){if(raw[i]==13||raw[i]==10){int end=i;if(raw[i]==13&&i+1<raw.length&&raw[i+1]==10)i++;out.add(new Line(num++,start,decodeText(Arrays.copyOfRange(raw,start,end))));start=i+1;}}if(start<raw.length)out.add(new Line(num,start,decodeText(Arrays.copyOfRange(raw,start,raw.length))));return out;}
 static int sectionCount(byte[]raw)throws Exception{int n=0;boolean first=true;for(Line l:lines(raw)){if(HEAD.matcher(l.text).matches())n++;else if(first)n++;first=false;}return n;}
 static Object key(String val,Field f)throws Exception{if(!clean(val,256))throw new IOException("bad value");if("numeric".equals(f.kind)){Matcher m=Pattern.compile("([+-]?[0-9]{1,16}(?:[.,][0-9]{1,8})?)[ \\t]+"+Pattern.quote(f.unit)).matcher(val);if(!m.matches())throw new IOException("kind/unit");return new BigDecimal(m.group(1).replace(',','.')).stripTrailingZeros();}if("date".equals(f.kind)){if(!val.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")||val.startsWith("0000"))throw new IOException("date");return LocalDate.parse(val);}return val;}
 static final class Hit{final Object value;final Map<String,Object>citation;Hit(Object v,Map<String,Object>c){value=v;citation=c;}}
 static List<Hit> fields(String p,byte[]raw,Field f)throws Exception{
  List<Hit>hits=new ArrayList<>();boolean selected=false,headingSeen=false;String fence=null;
  for(Line l:lines(raw)){String text=l.text;Matcher fm=FENCE.matcher(strip(text));boolean isFence=fm.matches();
   if(fence!=null){if(isFence&&fm.group(1).charAt(0)==fence.charAt(0)&&fm.group(1).length()>=fence.length()&&strip(fm.group(2)).isEmpty())fence=null;continue;}
   if(isFence){if(selected)throw new IOException("structured scope");fence=fm.group(1);continue;}
   if(text.indexOf('<')>=0||text.indexOf('>')>=0||text.indexOf('`')>=0)throw new IOException("unsupported markup outside fence");
   Matcher h=HEAD.matcher(text);if(h.matches()){headingSeen=true;selected=strip(h.group(1)).equals(f.subject);continue;}
   if(strip(text).isEmpty())continue;Matcher m=FIELD.matcher(text);if(!headingSeen||ws(text.codePointAt(0))||!m.matches())throw new IOException("structured scope");
   if(!selected||!strip(m.group(1)).equals(f.aspect))continue;
   String v=m.group(2).replaceFirst("[ \\t]+$","");Object k=key(v,f);int start=l.start+utf8(text.substring(0,m.start(2))).length,end=start+utf8(v).length;byte[]span=Arrays.copyOfRange(raw,start,end);if(!decodeText(span).equals(v))throw new IOException("span");
   hits.add(new Hit(k,map("path",p,"source_sha",digestBytes(raw),"line_start",(long)l.number,"line_end",(long)l.number,"byte_start",(long)start,"byte_end",(long)end,"span_sha",digestBytes(span),"quote",v)));
  }
  if(fence!=null)throw new IOException("unclosed fence");return hits;
 }
 static Map<String,Object> held(String status){return held(status,new ArrayList<>());}
 static Map<String,Object> held(String status,List<Object> citations){return map("status",status,"answer",null,"citations",citations,"truth_verified",false,"execution_authority",false);}
 /** Separate protected current manifest, no raw source or path list persisted.
  * Host gives one private storage slot per exact project. Not FTS or Keystore itself. */
 static final class Index{
  final Runner070.Storage store;final Auth auth;final String project;
  Index(String p,Runner070.Storage s,Auth a)throws Exception{if(!sha(p)||s==null||a==null||!DOMAIN.equals(a.domain))throw new IOException("index scope");project=p;store=s;auth=a;}
  Map<String,Object> open(String raw)throws Exception{Map<String,Object>x=auth.open(raw);if(!keys(x,"version","project","owner","manifest_sha","state","hashes","revision")||n(x,"version")!=1||!project.equals(x.get("project"))||!sha(x.get("owner"))||!sha(x.get("manifest_sha"))||!one(x.get("state"),"ready","revoked")||!s(x,"revision").matches("[a-f0-9]{32}"))throw new IOException("index");List<Object> hashes=arr(x.get("hashes"));if(hashes.size()>MAX_FILES||("ready".equals(x.get("state"))?hashes.isEmpty():!hashes.isEmpty()))throw new IOException("index rows");for(Object h:hashes)if(!sha(h))throw new IOException("hash");return x;}
  boolean matches(Map<String,Object>x,Scope s,String id)throws Exception{return project.equals(s.project)&&s.owner.equals(x.get("owner"))&&id.equals(x.get("manifest_sha"))&&"ready".equals(x.get("state"))&&arr(x.get("hashes")).size()==s.paths.size();}
  String current(Scope s)throws Exception{String id=s.identity(),raw=store.load();if(raw==null||!matches(open(raw),s,id))throw new IOException("scope");return raw;}
  boolean rebuild(Scope s,boolean explicit)throws Exception{
   if(!explicit||!project.equals(s.project))return false;String id=s.identity(),old=store.load();if(old!=null&&!s.owner.equals(open(old).get("owner")))return false;
   List<Object> hashes=new ArrayList<>();int count=0;for(String p:s.paths){byte[]b=s.read(p);hashes.add(digestBytes(b));count+=sectionCount(b);if(count>MAX_SECTIONS)return false;}for(int i=0;i<s.paths.size();i++)if(!hashes.get(i).equals(digestBytes(s.read(s.paths.get(i)))))return false;
   if(!id.equals(s.identity()))return false;return store.cas(old,auth.seal(map("version",1L,"project",project,"owner",s.owner,"manifest_sha",id,"state","ready","hashes",hashes,"revision",revision())));
  }
  boolean clear(Scope s,boolean explicit)throws Exception{if(!explicit)return false;String id=s.identity(),old=current(s);if(!id.equals(s.identity()))return false;return store.cas(old,auth.seal(map("version",1L,"project",project,"owner",s.owner,"manifest_sha",id,"state","revoked","hashes",new ArrayList<>(),"revision",revision())));}
  Map<String,Object> inspect(Scope s,Field f,BooleanSupplier cancelled){
   if(s==null||f==null||!s.authorized||!f.valid())return held("hold");
   String expected,id;Map<String,Object>x;try{id=s.identity();expected=current(s);x=open(expected);}catch(Exception e){return held("hold");}
   try{
    List<byte[]>raws=new ArrayList<>();List<Object>hashes=arr(x.get("hashes"));int count=0;
    for(int i=0;i<s.paths.size();i++){if(cancelled.getAsBoolean())return held("cancelled");byte[]b=s.read(s.paths.get(i));if(!hashes.get(i).equals(digestBytes(b)))return held("stale");raws.add(b);count+=sectionCount(b);if(count>MAX_SECTIONS)return held("unsupported");}
    if(!id.equals(s.identity())||!expected.equals(store.load()))return held("stale");List<Hit>hits=new ArrayList<>();for(int i=0;i<raws.size();i++){if(cancelled.getAsBoolean())return held("cancelled");try{hits.addAll(fields(s.paths.get(i),raws.get(i),f));}catch(Exception e){return held("unsupported");}}
    for(int i=0;i<s.paths.size();i++){if(cancelled.getAsBoolean())return held("cancelled");if(!hashes.get(i).equals(digestBytes(s.read(s.paths.get(i)))))return held("stale");}
    if(cancelled.getAsBoolean())return held("cancelled");if(!id.equals(s.identity())||!expected.equals(store.load()))return held("stale");if(hits.isEmpty())return held("missing");if(hits.size()>16)return held("unsupported");List<Object>cites=new ArrayList<>();boolean conflict=false;for(Hit h:hits){cites.add(h.citation);conflict|=!hits.get(0).value.equals(h.value);}if(conflict)return held("conflict",cites);
    return map("status","document_value","answer",hits.get(0).citation.get("quote"),"citations",cites,"truth_verified",false,"execution_authority",false);
   }catch(Exception e){return held("stale");}
  }
 }
 static final class Session{
  final Index index;final Owner context;final LongSupplier millis;Pending pending;
  static final class Pending{final String token,scope,question,field,ctx,raw;final long issued;Pending(String t,String s,String q,String f,String c,String r,long i){token=t;scope=s;question=q;field=f;ctx=c;raw=r;issued=i;}}
  Session(Index i,Owner c,LongSupplier m){index=i;context=c;millis=m;}
  synchronized Map<String,Object> review(Scope s,String question,Field f,boolean explicit){pending=null;if(!explicit||!clean(question,500)||f==null||!f.valid())return null;try{String id=s.identity(),ctx=context.current(),raw=index.current(s);if(ctx==null||ctx.isEmpty())return null;byte[] nonce=new byte[16];new SecureRandom().nextBytes(nonce);String token=hex(nonce);pending=new Pending(token,id,digestBytes(utf8(question)),digest(f.value()),ctx,raw,millis.getAsLong());return map("token",token,"status","advisory_only","source_read",false,"subject",f.subject,"aspect",f.aspect,"kind",f.kind,"unit",f.unit,"execution_authority",false);}catch(Exception e){return null;}}
  synchronized Map<String,Object> execute(String token,Scope s,String question,Field f,boolean explicit,BooleanSupplier cancel){Pending p=pending;pending=null;if(!explicit||p==null||f==null||!f.valid()||!clean(question,500))return held("hold");try{long age=Math.subtractExact(millis.getAsLong(),p.issued);if(age<0||age>120000||!p.token.equals(token)||!p.scope.equals(s.identity())||!p.question.equals(digestBytes(utf8(question)))||!p.field.equals(digest(f.value()))||!p.ctx.equals(context.current())||!p.raw.equals(index.current(s)))return held("hold");Map<String,Object>r=index.inspect(s,f,()->{try{return cancel.getAsBoolean()||!p.ctx.equals(context.current());}catch(Exception e){return true;}});return p.ctx.equals(context.current())?r:held("hold");}catch(Exception e){return held("hold");}}
 }
}
