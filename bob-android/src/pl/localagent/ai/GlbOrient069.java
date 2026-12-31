package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;
final class GlbOrient069 {
 static final int CAP=GlbFit062.CAP;
 static final String BAD="Nie obróciłem modelu GLB. Wymagam kompletnej statycznej sceny bez animacji, rozszerzeń i bez osobliwych transformacji, kąta od 0,01 do 180 stopni (także ujemnego) oraz osi X/Y/Z świata glTF. Limit 6 MiB i 20 tys. trójkątów. Oryginał bez zmian.";
 static final Pattern RE=Pattern.compile("(?iu)(?:obróć|obroc|przekręć|przekrec)\\s+(?:cały|caly)\\s+model\\s+GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+o\\s+(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)\\s*(?:stopni|stopnie|°)\\s+(?:wokół|wokol)\\s+osi\\s+([XYZ])((?:,?\\s+i?\\s*(?:postaw|ustaw)\\s+na\\s+(?:podłożu|podlozu|ziemi)))?[?!]?");
 static String[] request(String text){Matcher m=RE.matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2).replace(',','.'),m.group(3).toUpperCase(Locale.ROOT),m.group(4)==null?"no":"yes"}:null;}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static double[] point(double[] m,double[] p){return new double[]{m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12],m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13],m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14]};}
 static GlbFit062.Result build(File cache,byte[] raw,double angle,String axis,boolean ground)throws Exception{
  need(raw.length>=28&&raw.length<=CAP&&axis.length()==1&&"XYZ".contains(axis)&&Math.abs(angle)>=.01&&Math.abs(angle)<=180);
  ByteBuffer h=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);need(h.getInt()==0x46546c67&&h.getInt()==2&&h.getInt()==raw.length);
  int n=h.getInt();need(h.getInt()==0x4e4f534a&&n>=0&&n<=80000&&n%4==0&&28+n<=raw.length);
  String text=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw,20,n)).toString();
  JsonFormat052.validate(text);JSONObject doc=new JSONObject(text);need("2.0".equals(doc.getJSONObject("asset").getString("version"))&&doc.getJSONArray("scenes").length()==1&&(!doc.has("scene")||GlbScene060.idx(doc.get("scene"))==0));GlbFit062.check(doc,0);
  File a=File.createTempFile("orient-src-",".glb",cache),b=null;
  try{
   GlbFit062.write(a,raw);List<double[][]> tris=new ArrayList<>(),after=new ArrayList<>();try(FileInputStream in=new FileInputStream(a)){GlbScene060.inspect(in.getChannel(),tris);}
   GlbRelativePlace066.Ranges rs=new GlbRelativePlace066.Ranges(doc);need(rs.cursor==tris.size()&&rs.records.size()==doc.getJSONArray("nodes").length()&&tris.size()>0&&tris.size()<=20000&&rs.records.size()<1000);
   for(GlbRelativePlace066.Range r:rs.records.values())GlbRelativePlace066.local(r.world,new double[3]);
   double[][] ab=GlbRelativePlace066.bounds(tris,0,tris.size());double[] center=new double[3];for(int k=0;k<3;k++){need(Math.abs(ab[0][k])<=10000&&Math.abs(ab[1][k])<=10000);center[k]=(ab[0][k]+ab[1][k])/2;}
   double[] q={0,0,0,Math.cos(Math.toRadians(angle)/2)};q["XYZ".indexOf(axis)]=Math.sin(Math.toRadians(angle)/2);double[] rot=GlbScene060.matrix(new JSONObject().put("rotation",GlbFit062.array(q))),c=point(rot,center),shift=new double[3];for(int k=0;k<3;k++)shift[k]=center[k]-c[k];
   double floor=Double.POSITIVE_INFINITY;for(double[][] t:tris)for(double[] p:t)floor=Math.min(floor,point(rot,p)[1]+shift[1]);if(ground)shift[1]-=floor;
   JSONArray nodes=doc.getJSONArray("nodes");JSONObject scene=doc.getJSONArray("scenes").getJSONObject(0);JSONArray roots=scene.getJSONArray("nodes");String name="Bob rigid orientation";Set<String> names=new HashSet<>();for(int k=0;k<nodes.length();k++)names.add(nodes.getJSONObject(k).optString("name"));while(names.contains(name))name+="_";
   scene.put("nodes",new JSONArray().put(nodes.length()));nodes.put(new JSONObject().put("name",name).put("rotation",GlbFit062.array(q)).put("translation",GlbFit062.array(shift)).put("children",roots));
   byte[] js=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-js.length%4)%4,bin=raw.length-20-n,total=20+js.length+pad+bin;need(total<=CAP);
   ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(js.length+pad).putInt(0x4e4f534a).put(js);for(int k=0;k<pad;k++)out.put((byte)32);out.put(raw,20+n,bin);
   byte[] data=out.array();b=File.createTempFile("orient-result-",".glb",cache);GlbFit062.write(b,data);try(FileInputStream in=new FileInputStream(b)){GlbScene060.inspect(in.getChannel(),after);}
   need(tris.size()==after.size()&&Arrays.equals(Arrays.copyOfRange(raw,20+n,raw.length),Arrays.copyOfRange(data,20+js.length+pad,data.length)));
   for(int i=0;i<tris.size();i++)for(int j=0;j<3;j++){double[] p=point(rot,tris.get(i)[j]);for(int k=0;k<3;k++){double wanted=p[k]+shift[k];need(Math.abs(wanted-after.get(i)[j][k])<=Math.max(1e-7,1e-9*Math.abs(wanted)));}}
   double[][] bb=GlbRelativePlace066.bounds(after,0,after.size());need(!ground||Math.abs(bb[0][1])<=1e-7);
   GlbFit062.Result result=new GlbFit062.Result();result.png=GlbPreview060.raster(after,"iso",null);
   JSONObject report=new JSONObject().put("source_sha256",ArtifactPhoto.sha(raw)).put("output_sha256",ArtifactPhoto.sha(data)).put("bin_sha256",ArtifactPhoto.sha(Arrays.copyOfRange(raw,28+n,raw.length))).put("bin_unchanged",true).put("world_axis",axis).put("angle_deg",angle).put("pivot_before_m",GlbFit062.array(center)).put("translation_m",GlbFit062.array(shift)).put("grounded_y0",ground).put("bounds_before",GlbRelativePlace066.arr(ab)).put("bounds_after",GlbRelativePlace066.arr(bb)).put("triangles",after.size()).put("nodes_preserved",nodes.length()-1).put("preview","geometry_only");
   ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream z=new ZipOutputStream(bytes)){GlbFit062.zip(z,"model.glb",data);GlbFit062.zip(z,"preview.png",result.png);GlbFit062.zip(z,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}
   result.archive=bytes.toByteArray();need(result.archive.length<=ArtifactPhoto.MAX_ZIP);
   result.answer=String.format(Locale.ROOT,"Obróciłem cały model GLB o %.2f° wokół osi %s świata glTF (Y w górę), względem środka wcześniejszego obrysu. %sSprawdziłem wszystkie %d trójkąty; hierarchia i osadzone dane geometrii, UV i materiałów bez zmian. Dodana sztywna transformacja nadrzędna. ZIP zawiera nowy GLB i podgląd bez tekstur; oryginał zachowany.",angle,axis,ground?"Po obrocie najniższy punkt ustawiony na Y=0. ":"",after.size());return result;
  }finally{a.delete();if(b!=null)b.delete();}
 }
}
