package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.charset.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class GlbWeights059 {
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+wagi\\s+(?:szkieletu|skinningu)\\s+GLB\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.glb)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static long integer(Object x)throws Exception{if(!(x instanceof Integer||x instanceof Long)||((Number)x).longValue()<0)throw new IOException("index");return ((Number)x).longValue();}
 static ByteBuffer read(FileChannel ch,long offset,int n)throws Exception{return ByteBuffer.wrap(ZipMetadata056.read(ch,offset,n)).order(ByteOrder.LITTLE_ENDIAN);}
 static final class Counter{
  final FileChannel ch;final long base,bs;final JSONArray views,acc;final Map<String,long[]> cache=new HashMap<>();int samples;long used;
  Counter(FileChannel c,long o,long b,JSONArray v,JSONArray a){ch=c;base=o;bs=b;views=v;acc=a;}
  long[] weights(long i,long vertices)throws Exception{
   String key=i+":"+vertices;if(cache.containsKey(key))return cache.get(key);if(i>=acc.length())throw new IOException("accessor");JSONObject a=acc.getJSONObject((int)i);
   Object norm=a.has("normalized")?a.opt("normalized"):Boolean.FALSE;int type=a.optInt("componentType"),step=type==5126&&Boolean.FALSE.equals(norm)?4:type==5121&&Boolean.TRUE.equals(norm)?1:type==5123&&Boolean.TRUE.equals(norm)?2:0;
   if(!"VEC4".equals(a.optString("type"))||step==0||a.has("sparse")||a.has("extensions"))throw new IOException("unsupported");
   long count=integer(a.opt("count")),vIndex=integer(a.opt("bufferView")),ao=integer(a.has("byteOffset")?a.opt("byteOffset"):0);
   if(count<1||count!=vertices||count>200000||samples+count>200000||vIndex>=views.length())throw new IOException("limit");JSONObject v=views.getJSONObject((int)vIndex);
   long vo=integer(v.has("byteOffset")?v.opt("byteOffset"):0),vl=integer(v.opt("byteLength")),stride=integer(v.has("byteStride")?v.opt("byteStride"):4*step);
   if(integer(v.opt("buffer"))!=0||v.has("extensions")||vo%step!=0||ao%step!=0||vo>bs||vl>bs-vo||ao>vl||stride<4*step||stride>252||stride%4!=0)throw new IOException("view");
   long span=(count-1)*stride+4*step;if(span>vl-ao||used+span>8000000)throw new IOException("limit");samples+=(int)count;used+=span;
   ByteBuffer b=read(ch,base+vo+ao,(int)span);long invalid=0,offsum=0,zero=0;
   for(int k=0;k<count;k++){b.position((int)(k*stride));boolean ok=true;double total=0;for(int j=0;j<4;j++){double x=step==4?b.getFloat():step==2?Short.toUnsignedInt(b.getShort())/65535.0:Byte.toUnsignedInt(b.get())/255.0;if(!Double.isFinite(x)||x<0||x>1)ok=false;total+=x;}if(!ok){invalid++;continue;}if(total<=1e-8)zero++;if(total<.98||total>1.02)offsum++;}
   long[] out={count,invalid,offsum,zero};cache.put(key,out);return out;
  }
 }
 static String inspect(FileChannel ch)throws Exception{long size=ch.size();if(size<28||size>2147483648L)throw new IOException("size");ByteBuffer h=read(ch,0,12);if(h.getInt()!=0x46546c67||h.getInt()!=2||Integer.toUnsignedLong(h.getInt())!=size)throw new IOException("header");ByteBuffer j=read(ch,12,8);long n=Integer.toUnsignedLong(j.getInt());if(j.getInt()!=0x4e4f534a||n>2000000||n%4!=0||20+n+8>size)throw new IOException("JSON");long off=20+n;JSONObject doc=new JSONObject(StandardCharsets.UTF_8.newDecoder().decode(read(ch,20,(int)n)).toString());ByteBuffer bin=read(ch,off,8);long len=Integer.toUnsignedLong(bin.getInt()),base=off+8;if(bin.getInt()!=0x004e4942||len%4!=0||base+len>size)throw new IOException("BIN");JSONArray buf=doc.getJSONArray("buffers"),views=doc.getJSONArray("bufferViews"),acc=doc.getJSONArray("accessors"),meshes=doc.getJSONArray("meshes");JSONObject b=buf.getJSONObject(0);long bs=integer(b.opt("byteLength"));if(b.has("uri")||len<bs||len-bs>3||meshes.length()>512)throw new IOException("buffer");Counter counter=new Counter(ch,base,bs,views,acc);int good=0,bad=0,held=0,unskinned=0;List<String> rows=new ArrayList<>();
  for(int mi=0;mi<meshes.length();mi++){JSONArray prims=meshes.getJSONObject(mi).getJSONArray("primitives");if(prims.length()>512)throw new IOException("primitives");
   for(int pi=0;pi<prims.length();pi++){if(rows.size()>=20){held++;continue;}String name="Siatka "+(mi+1)+", prymityw "+(pi+1);
    try{JSONObject p=prims.getJSONObject(pi);if(p.has("extensions"))throw new IOException("primitive");JSONObject a=p.getJSONObject("attributes");Set<String> sets=new HashSet<>();Iterator<String> it=a.keys();while(it.hasNext()){String k=it.next();if(k.startsWith("WEIGHTS_")||k.startsWith("JOINTS_"))sets.add(k);}if(sets.isEmpty()){unskinned++;continue;}if(!sets.equals(new HashSet<>(Arrays.asList("WEIGHTS_0","JOINTS_0"))))throw new IOException("multi");
     long pos=integer(a.opt("POSITION")),ji=integer(a.opt("JOINTS_0"));if(pos>=acc.length()||ji>=acc.length())throw new IOException("accessor");JSONObject pa=acc.getJSONObject((int)pos),ja=acc.getJSONObject((int)ji);long count=integer(pa.opt("count"));if(!"VEC3".equals(pa.optString("type"))||!"VEC4".equals(ja.optString("type"))||integer(ja.opt("count"))!=count)throw new IOException("count");long[] r=counter.weights(integer(a.opt("WEIGHTS_0")),count);if(r[1]>0||r[2]>0)bad++;else good++;
     rows.add(name+": wierzchołki "+r[0]+", wartości niepoprawne "+r[1]+", suma poza 0.98–1.02: "+r[2]+", zerowe wagi "+r[3]+".");
    }catch(Exception e){held++;rows.add(name+": niepotwierdzone wagi.");}
   }
  }
  return "GLB: wagi w tolerancji "+good+", z odchyleniami "+bad+", niepotwierdzone "+held+", bez wag "+unskinned+". Odczytane wektory "+counter.samples+".\n"+String.join("\n",rows)+"\nKontrola jednego zestawu WEIGHTS_0 w BIN, tolerancja pomocnicza 0.98–1.02; nie weryfikuję indeksów JOINTS, anatomii, wiązania ani animacji. Bez zmian pliku.";
 }
}
