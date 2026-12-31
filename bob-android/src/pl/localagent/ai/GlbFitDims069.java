package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;
final class GlbFitDims069 {
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie dopasowałem wymiarów modelu GLB. Wskaż statyczny kompletny model, trzy wymiary X/Y/Z od 1 do 10000 cm i wyraźnie zezwól na zmianę proporcji. Nie zmieniam animacji, rigów ani osobliwych transformacji. Limit 6 MiB, 20 tys. trójkątów i skala każdego wymiaru od 0,001 do 1000. Oryginał zachowany.";
 static final String N="([0-9]{1,5}(?:[.,][0-9]{1,2})?)";
 static final String PREFIX="(?iu)(?:dopasuj|przeskaluj|ustaw)\\s+(?:cały |caly )?model\\s+GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+do\\s+(?:wymiarów|wymiarow)\\s+";
 static final String SUFFIX="(?:,?\\s*bez\\s+zachowania\\s+proporcji)(,?\\s+(?:i\\s+)?(?:postaw|ustaw)\\s+na\\s+(?:podłożu|podlozu|ziemi))?[?!]?";
 static final Pattern RE=Pattern.compile(PREFIX+N+"\\s*(?:x|×)\\s*"+N+"\\s*(?:x|×)\\s*"+N+"\\s*cm\\s*\\(X/Y/Z\\)"+SUFFIX),NAMED=Pattern.compile(PREFIX+"(?:szerokość|szerokosc)\\s+"+N+"\\s*cm,?\\s+(?:wysokość|wysokosc)\\s+"+N+"\\s*cm,?\\s+(?:głębokość|glebokosc)\\s+"+N+"\\s*cm"+SUFFIX);
 static final Pattern HEAD=Pattern.compile(PREFIX+"(?:[0-9]|szerokość|szerokosc)");
 static String[] request(String text){Matcher m=RE.matcher(text.trim());if(!m.matches()){m=NAMED.matcher(text.trim());if(!m.matches())return HEAD.matcher(text.trim()).find()?new String[0]:null;}return new String[]{m.group(1),m.group(2).replace(',','.'),m.group(3).replace(',','.'),m.group(4).replace(',','.'),m.group(5)==null?"no":"yes"};}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static GlbFit062.Result build(File cache,byte[] raw,double[] targets,boolean ground)throws Exception{
  need(raw.length>=28&&raw.length<=CAP&&targets.length==3);for(double t:targets)need(t>=.01&&t<=100);
  ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);need(h.getInt()==0x46546c67&&h.getInt()==2&&h.getInt()==raw.length);
  int n=h.getInt();need(h.getInt()==0x4e4f534a&&n>=0&&n<=80000&&n%4==0&&28+n<=raw.length);
  String text=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();
  JsonFormat052.validate(text);JSONObject doc=new JSONObject(text);need("2.0".equals(doc.getJSONObject("asset").getString("version"))&&doc.getJSONArray("scenes").length()==1&&(!doc.has("scene")||GlbScene060.idx(doc.get("scene"))==0));GlbFit062.check(doc,0);
  File a=File.createTempFile("fitdims-src-",".glb",cache),b=null;
  try{
   GlbFit062.write(a,raw);List<double[][]> tris=new ArrayList<>(),after=new ArrayList<>();try(FileInputStream in=new FileInputStream(a)){GlbScene060.inspect(in.getChannel(),tris);}
   GlbRelativePlace066.Ranges rs=new GlbRelativePlace066.Ranges(doc);need(rs.cursor==tris.size()&&rs.records.size()==doc.getJSONArray("nodes").length()&&tris.size()>0&&tris.size()<=20000&&rs.records.size()<1000);
   for(GlbRelativePlace066.Range r:rs.records.values())GlbRelativePlace066.local(r.world,new double[3]);
   double[][] ab=GlbRelativePlace066.bounds(tris,0,tris.size());double[] center=new double[3],size=new double[3],scale=new double[3],shift=new double[3];boolean changed=false;
   for(int k=0;k<3;k++){need(Math.abs(ab[0][k])<=10000&&Math.abs(ab[1][k])<=10000);size[k]=ab[1][k]-ab[0][k];need(size[k]>1e-8);center[k]=(ab[0][k]+ab[1][k])/2;scale[k]=targets[k]/size[k];need(scale[k]>=.001&&scale[k]<=1000);changed|=Math.abs(scale[k]-1)>1e-9;shift[k]=center[k]*(1-scale[k]);}
   need(changed||ground&&Math.abs(ab[0][1])>1e-8);if(ground)shift[1]=-ab[0][1]*scale[1];
   JSONArray nodes=doc.getJSONArray("nodes");JSONObject scene=doc.getJSONArray("scenes").getJSONObject(0);JSONArray roots=scene.getJSONArray("nodes");String name="Bob independent dimensions";Set<String> names=new HashSet<>();for(int k=0;k<nodes.length();k++)names.add(nodes.getJSONObject(k).optString("name"));while(names.contains(name))name+="_";
   scene.put("nodes",new JSONArray().put(nodes.length()));nodes.put(new JSONObject().put("name",name).put("scale",GlbFit062.array(scale)).put("translation",GlbFit062.array(shift)).put("children",roots));
   byte[] js=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-js.length%4)%4,bin=raw.length-20-n,total=20+js.length+pad+bin;need(total<=CAP);
   ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(js.length+pad).putInt(0x4e4f534a).put(js);for(int k=0;k<pad;k++)out.put((byte)32);out.put(raw,20+n,bin);
   byte[] data=out.array();b=File.createTempFile("fitdims-result-",".glb",cache);GlbFit062.write(b,data);try(FileInputStream in=new FileInputStream(b)){GlbScene060.inspect(in.getChannel(),after);}
   need(tris.size()==after.size()&&Arrays.equals(Arrays.copyOfRange(raw,20+n,raw.length),Arrays.copyOfRange(data,20+js.length+pad,data.length)));
   for(int i=0;i<tris.size();i++)for(int j=0;j<3;j++)for(int k=0;k<3;k++){double wanted=tris.get(i)[j][k]*scale[k]+shift[k];need(Math.abs(wanted-after.get(i)[j][k])<=Math.max(1e-7,1e-9*Math.abs(wanted)));}
   double[][] bb=GlbRelativePlace066.bounds(after,0,after.size());double[] dims=new double[3];for(int k=0;k<3;k++){dims[k]=bb[1][k]-bb[0][k];need(Math.abs(dims[k]-targets[k])<=Math.max(1e-7,1e-9*targets[k]));}need(!ground||Math.abs(bb[0][1])<=1e-7);
   GlbFit062.Result result=new GlbFit062.Result();result.png=GlbPreview060.raster(after,"iso",null);
   JSONObject report=new JSONObject().put("source_sha256",ArtifactPhoto.sha(raw)).put("output_sha256",ArtifactPhoto.sha(data)).put("bin_sha256",ArtifactPhoto.sha(Arrays.copyOfRange(raw,28+n,raw.length))).put("bin_unchanged",true).put("scale_xyz",GlbFit062.array(scale)).put("pivot_before_m",GlbFit062.array(center)).put("translation_m",GlbFit062.array(shift)).put("grounded_y0",ground).put("bounds_before",GlbRelativePlace066.arr(ab)).put("bounds_after",GlbRelativePlace066.arr(bb)).put("dimensions_before_m",GlbFit062.array(size)).put("dimensions_after_m",GlbFit062.array(dims)).put("targets_m",GlbFit062.array(targets)).put("triangles",after.size()).put("nodes_preserved",nodes.length()-1).put("preview","geometry_only");
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream z=new ZipOutputStream(bytes)){GlbFit062.zip(z,"model.glb",data);GlbFit062.zip(z,"preview.png",result.png);GlbFit062.zip(z,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   result.archive=bytes.toByteArray();need(result.archive.length<=ArtifactPhoto.MAX_ZIP);
   result.answer=String.format(Locale.ROOT,"Dopasowałem niezależne wymiary GLB (X/Y/Z świata glTF, Y to wysokość): %.2f × %.2f × %.2f cm. Zastosowałem niezależną skalę; tekstury zmieniają rozmiar wraz z geometrią. %sSprawdziłem wszystkie %d trójkąty; hierarchia i osadzone dane geometrii, UV i materiałów bez zmian. Skala zapisana w nowym nadrzędnym węźle; podgląd bez tekstur. Oryginał zachowany, ZIP zawiera nowy GLB.",dims[0]*100,dims[1]*100,dims[2]*100,ground?"Najniższy punkt ustawiony na Y=0. ":"",after.size());return result;
  }finally{a.delete();if(b!=null)b.delete();}
 }
}
