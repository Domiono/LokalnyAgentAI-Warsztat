package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.charset.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class GlbUv061 {
 static final String BAD="Nie potwierdziłem danych UV w pliku GLB 2.0.";
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:mapowanie\\s+|współrzędne\\s+|wspolrzedne\\s+)?UV(?:0)?\\s+GLB\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.glb)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static long num(Object x)throws Exception{return GlbIndices059.integer(x);}
 static long at(JSONObject x,String k,long fallback)throws Exception{return x.has(k)?num(x.get(k)):fallback;}
 static JSONObject get(JSONArray a,Object key)throws Exception{long i=num(key);if(i>=a.length())throw new IOException(BAD);JSONObject v=a.getJSONObject((int)i);if(v.has("extensions")||v.has("sparse"))throw new IOException(BAD);return v;}
 static ByteBuffer read(FileChannel ch,long at,int n)throws Exception{return GlbIndices059.read(ch,at,n);}
 static final class Block { ByteBuffer data; int stride; Block(ByteBuffer b,int s){data=b;stride=s;} }
 static final class Reader {
  final FileChannel ch;final long base,bs;final JSONArray views;long used;
  Reader(FileChannel c,long o,long b,JSONArray v){ch=c;base=o;bs=b;views=v;}
  Block block(JSONObject a,int width,int step,boolean allowStride)throws Exception{
   long count=num(a.opt("count"));JSONObject v=get(views,a.opt("bufferView"));long ao=at(a,"byteOffset",0),vo=at(v,"byteOffset",0),vl=num(v.opt("byteLength")),stride=at(v,"byteStride",width);
   if(count<1||count>300000||num(v.opt("buffer"))!=0||vo%step!=0||ao%step!=0||vo>bs||vl>bs-vo||stride<width||stride>252||stride%step!=0||(!allowStride&&v.has("byteStride")))throw new IOException(BAD);
   long span=(count-1)*stride+width;if(ao>vl||span>vl-ao||used+span>8000000)throw new IOException(BAD);used+=span;return new Block(read(ch,base+vo+ao,(int)span),(int)stride);
  }
 }
 static boolean finite(double x){return !Double.isNaN(x)&&!Double.isInfinite(x);}
 static double getUv(ByteBuffer b,int offset,int ct){return ct==5126?b.getFloat(offset):ct==5121?Byte.toUnsignedInt(b.get(offset))/255.0:Short.toUnsignedInt(b.getShort(offset))/65535.0;}
 static final class Metrics { int checked,missing,held,vertices,bad,outside,triangles,flat,unknown; }
 static String inspect(FileChannel ch)throws Exception{return inspect(ch,null);}
 static String inspect(FileChannel ch,Metrics m)throws Exception{
  long size=ch.size();if(size<28||size>2147483648L)throw new IOException(BAD);ByteBuffer h=read(ch,0,12);if(h.getInt()!=0x46546c67||h.getInt()!=2||Integer.toUnsignedLong(h.getInt())!=size)throw new IOException(BAD);ByteBuffer j=read(ch,12,8);long n=Integer.toUnsignedLong(j.getInt());if(j.getInt()!=0x4e4f534a||n>2000000||n%4!=0||20+n+8>size)throw new IOException(BAD);long off=20+n;JSONObject doc=new JSONObject(StandardCharsets.UTF_8.newDecoder().decode(read(ch,20,(int)n)).toString());ByteBuffer bin=read(ch,off,8);long len=Integer.toUnsignedLong(bin.getInt()),base=off+8;if(bin.getInt()!=0x004e4942||len%4!=0||base+len!=size)throw new IOException(BAD);
  JSONArray bufs=doc.getJSONArray("buffers"),views=doc.getJSONArray("bufferViews"),acc=doc.getJSONArray("accessors"),meshes=doc.getJSONArray("meshes");if(bufs.length()!=1||meshes.length()>512)throw new IOException(BAD);JSONObject b=bufs.getJSONObject(0);long bs=num(b.opt("byteLength"));if(b.has("uri")||len<bs||len-bs>3)throw new IOException(BAD);
  Reader reader=new Reader(ch,base,bs,views);int checked=0,missing=0,held=0,vertices=0,indices=0,invalid=0,outside=0,triangles=0,flat=0,unknown=0;List<String> rows=new ArrayList<>();
  for(int mi=0;mi<meshes.length();mi++){JSONArray ps=meshes.getJSONObject(mi).getJSONArray("primitives");if(ps.length()>512)throw new IOException(BAD);for(int pi=0;pi<ps.length();pi++){
   if(rows.size()>=20){held++;continue;}String name="Siatka "+(mi+1)+", prymityw "+(pi+1);
   try{JSONObject p=ps.getJSONObject(pi);if(p.has("extensions")||at(p,"mode",4)!=4)throw new IOException(BAD);JSONObject attrs=p.getJSONObject("attributes");if(!attrs.has("TEXCOORD_0")){missing++;rows.add(name+": brak deklaracji UV0 (nie zawsze potrzebna).");continue;}
    JSONObject a=get(acc,attrs.opt("TEXCOORD_0")),pos=get(acc,attrs.opt("POSITION"));long count=num(a.opt("count"));if(count<1||count+vertices>200000||!"VEC3".equals(pos.optString("type"))||num(pos.opt("count"))!=count||!"VEC2".equals(a.optString("type")))throw new IOException(BAD);long ct=num(a.opt("componentType"));int step;if(ct==5126&&!a.optBoolean("normalized",false))step=4;else if((ct==5121||ct==5123)&&Boolean.TRUE.equals(a.opt("normalized")))step=ct==5121?1:2;else throw new IOException(BAD);
    Block uv=reader.block(a,2*step,step,true);int ic;int[] order=null;if(p.has("indices")){JSONObject ia=get(acc,p.opt("indices"));long t=num(ia.opt("componentType"));int st=t==5121?1:t==5123?2:t==5125?4:0;long cnt=num(ia.opt("count"));if(st==0||cnt<1||cnt+indices>300000||cnt%3!=0||!"SCALAR".equals(ia.optString("type"))||ia.optBoolean("normalized",false))throw new IOException(BAD);ic=(int)cnt;Block ib=reader.block(ia,st,st,false);order=new int[ic];for(int k=0;k<ic;k++){long id=st==1?Byte.toUnsignedInt(ib.data.get()):st==2?Short.toUnsignedInt(ib.data.getShort()):Integer.toUnsignedLong(ib.data.getInt());if(id>=count)throw new IOException(BAD);order[k]=(int)id;}}
    else{ic=(int)count;if(ic%3!=0||ic+indices>300000)throw new IOException(BAD);}
    double[] u=new double[(int)count],v=new double[(int)count];int bad=0,out=0,collapsed=0,not=0;for(int k=0;k<count;k++){u[k]=getUv(uv.data,k*uv.stride,(int)ct);v[k]=getUv(uv.data,k*uv.stride+step,(int)ct);if(!finite(u[k])||!finite(v[k]))bad++;else if(u[k]<0||u[k]>1||v[k]<0||v[k]>1)out++;}
    for(int k=0;k<ic;k+=3){int x=order==null?k:order[k],y=order==null?k+1:order[k+1],z=order==null?k+2:order[k+2];if(!finite(u[x])||!finite(v[x])||!finite(u[y])||!finite(v[y])||!finite(u[z])||!finite(v[z])){not++;continue;}if((u[y]-u[x])*(v[z]-v[x])-(v[y]-v[x])*(u[z]-u[x])==0)collapsed++;}
    checked++;vertices+=(int)count;indices+=ic;invalid+=bad;outside+=out;triangles+=ic/3;flat+=collapsed;unknown+=not;rows.add(name+": pary UV0 "+count+", niepoprawne liczbowe "+bad+", poza 0–1 "+out+"; trójkąty z zerowym polem UV "+collapsed+"/"+(ic/3)+", nieocenione "+not+".");
   }catch(Exception e){held++;rows.add(name+": dane UV0 niepotwierdzone.");}
  }}
  if(m!=null){m.checked=checked;m.missing=missing;m.held=held;m.vertices=vertices;m.bad=invalid;m.outside=outside;m.triangles=triangles;m.flat=flat;m.unknown=unknown;}
  return "UV0 GLB: sprawdzone prymitywy "+checked+", bez UV0 "+missing+", niepotwierdzone "+held+".\nPary UV0 "+vertices+"; NaN/Inf "+invalid+"; poza 0–1 "+outside+". Trójkąty o zerowym polu UV: "+flat+"/"+triangles+"; nieocenione "+unknown+".\n"+String.join("\n",rows)+"\nOdczyt BIN: UV0 float lub znormalizowane unsigned byte/short i indeksy TRIANGLES. Poza 0–1 może być celowe przy powtarzaniu tekstury; zerowe pole nie dowodzi widocznego błędu. Nie renderuję, nie oceniam nakładania wysp ani nie zmieniam pliku.";
 }
}
