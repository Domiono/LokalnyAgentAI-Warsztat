package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
final class RadialGoal068 {
 static final String BAD="Nie utworzyłem bryły obrotowej. Potrzebuję jednej bryły, dokładnej wysokości oraz średnicy lub promienia. Dla własnego profilu podaj kolejne wysokości i średnice lub promienie, od 0 cm; promień 0 jest możliwy tylko na końcu profilu. Nie zgaduję dodatkowych wymiarów ani materiałów.";
 static final String N="([0-9]{1,3}(?:[.,][0-9]{1,2})?)";
 static final Pattern HEAD=Pattern.compile("^(?:(?:prosze|teraz)[, ]+)*(?:zrob|stworz|zbuduj|wymodeluj|chce|chcialbym|chcialabym|potrzebuje) (?:mi )?(?:(?:model(?:u)? 3d|model(?:u)?) )?(walec|walca|stozek sciety|stozka scietego|stozek|stozka|bryle obrotowa|bryly obrotowej)(?: 3d)?(?= |[.,:;]|$)");
 static final Pattern DIM=Pattern.compile("(wysokosc|wysokosci|srednica|srednicy|promien|promieniu|promienia)(?: (podstawy|dna|gory|gornej podstawy|dolnej podstawy|na dole|na gorze))? "+N+" cm");
 static final Pattern ROW=Pattern.compile("(?:na wysokosci|wysokosc) "+N+" cm(?:,? (?:ma|jest))?[, ]+?(srednica|srednicy|promien|promieniu) "+N+" cm");
 static final Pattern COLOR=Pattern.compile("(?:[,;.]?\\s+)(?:w kolorze|kolorze|kolor) #?([a-f0-9]{6})$");
 static final Pattern SEP=Pattern.compile("(?:,\\s*(?:i )?| i | oraz |;\\s*|\\.\\s+)");
 static final int S=64;
 static class Cmd {double[][] profile;String color;Cmd(){profile=new double[0][];color="9ca0a6";}Cmd(double[][] p,String c){profile=p;color=c;}}
 static double cm(String v){return Double.parseDouble(v.replace(',','.'))/100;}
 static double radius(String k,String v){return cm(v)/(k.startsWith("srednic")?2:1);}
 static Cmd request(String text){
  if(text==null||text.length()>1200)return null;String t=NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  Matcher h=HEAD.matcher(t);if(!h.find())return null;String kind=h.group(1),body=t.substring(h.end()).replaceAll("^[ .,:;]+|[ .,:;]+$",""),color="9ca0a6";
  Matcher m=COLOR.matcher(body);if(m.find()){color=m.group(1);body=body.substring(0,m.start()).replaceAll("[ ,.;]+$","");}
  List<double[]> p=new ArrayList<>();
  if(kind.contains("bryl")){
   for(String row:body.split("[.;](?=\\s|$)\\s*",-1)){Matcher r=ROW.matcher(row);if(!r.matches())return new Cmd();p.add(new double[]{cm(r.group(1)),radius(r.group(2),r.group(3))});}
  }else{
   body=body.replaceFirst("^(?:o |ma )","");Map<String,Double> values=new HashMap<>();
   while(!body.isEmpty()){
    m=DIM.matcher(body);if(!m.lookingAt())return new Cmd();String qualifier=m.group(2),key=m.group(1).startsWith("wysok")?"h":qualifier==null?"r":Arrays.asList("gory","gornej podstawy","na gorze").contains(qualifier)?"top":"bottom";
    if(values.containsKey(key)||key.equals("h")&&qualifier!=null)return new Cmd();
    values.put(key,key.equals("h")?cm(m.group(3)):radius(m.group(1),m.group(3)));body=body.substring(m.end());if(body.isEmpty())break;
    Matcher sep=SEP.matcher(body);if(!sep.lookingAt())return new Cmd();body=body.substring(sep.end());
   }
   if(!values.containsKey("h"))return new Cmd();double H=values.get("h");
   if(kind.contains("sciet")){
    if(values.size()!=3||!values.containsKey("bottom")||!values.containsKey("top")||Math.min(values.get("top"),values.get("bottom"))<=0)return new Cmd();
    p.add(new double[]{0,values.get("bottom")});p.add(new double[]{H,values.get("top")});
   }else{
    if(values.size()!=2||!(values.containsKey("r")||values.containsKey("bottom")))return new Cmd();
    double r=values.containsKey("r")?values.get("r"):values.get("bottom");p.add(new double[]{0,r});p.add(new double[]{H,kind.startsWith("wal")?r:0});
   }
  }
  return new Cmd(p.toArray(new double[0][]),color);
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static double linear(String s){double v=Integer.parseInt(s,16)/255.;return v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4);}
 static String key(double[] p){return (p[0]==0?0:p[0])+":"+(p[1]==0?0:p[1])+":"+(p[2]==0?0:p[2]);}
 static GlbFit062.Result build(File cache,Cmd cmd)throws Exception{
  double[][] p=cmd.profile;int L=p.length;need(L>=2&&L<=12&&p[0][0]==0&&cmd.color.matches("[a-f0-9]{6}"));double R=0,H=p[L-1][0],expect=0;int N=0;
  for(int i=0;i<L;i++){double h=p[i][0],r=p[i][1];need(h>=0&&h<=4&&(r==0||r>=.01&&r<=2)&&(r!=0||i==0||i==L-1));R=Math.max(R,r);
   if(i>0){double a=p[i-1][1],d=h-p[i-1][0];need(d>=.001-1e-10&&(a>0||r>0));N+=S*((a>0?1:0)+(r>0?1:0));expect+=d*(a*a+a*r+r*r);}
  }
  if(p[0][1]>0)N+=S;if(p[L-1][1]>0)N+=S;expect*=S*Math.sin(2*Math.PI/S)/6;need(expect>0);
  GlbLathe063.Geometry g=new GlbLathe063.Geometry(N);double[][][] ring=new double[L][S][3];
  for(int i=0;i<L;i++)for(int j=0;j<S;j++){double a=2*Math.PI*j/S,r=p[i][1];ring[i][j]=r==0?new double[]{0,p[i][0],0}:new double[]{r*Math.cos(a),p[i][0],r*Math.sin(a)};}
  for(int i=0;i<L-1;i++){double v=p[i][0]/H,w=p[i+1][0]/H;double[][] a=ring[i],b=ring[i+1];
   for(int j=0;j<S;j++){int k=(j+1)%S;double u=j/(double)S,z=(j+1)/(double)S;
    if(p[i+1][1]>0)g.tri(a[j],b[j],b[k],new double[][]{{u,v},{u,w},{z,w}});
    if(p[i][1]>0)g.tri(a[j],b[k],a[k],new double[][]{{u,v},{z,w},{z,v}});
   }
  }
  for(int i:new int[]{0,L-1}){double h=p[i][0],r=p[i][1];if(r==0)continue;for(int j=0;j<S;j++){int k=(j+1)%S,a=i==0?j:k,b=i==0?k:j;
   g.tri(new double[]{0,h,0},ring[i][a],ring[i][b],new double[][]{{.5,.5},GlbLathe063.uv(ring[i][a],r),GlbLathe063.uv(ring[i][b],r)});
  }}
  Map<String,Integer> edges=new HashMap<>();double volume=0;for(double[][] t:g.triangles){double[] v=GlbLathe063.cross(t[1],t[2]);volume+=(t[0][0]*v[0]+t[0][1]*v[1]+t[0][2]*v[2])/6;for(int j=0;j<3;j++){String a=key(t[j]),b=key(t[(j+1)%3]);need(!a.equals(b));edges.put(a+"|"+b,edges.getOrDefault(a+"|"+b,0)+1);}}
  need(g.b.position()==g.b.capacity()&&Math.abs(volume-expect)<=Math.max(1e-9,expect*1e-6));for(Map.Entry<String,Integer> e:edges.entrySet()){String[] z=e.getKey().split("\\|");need(e.getValue()==1&&edges.getOrDefault(z[1]+"|"+z[0],0)==1);}
  JSONObject doc=new JSONObject("{\"asset\":{\"version\":\"2.0\",\"generator\":\"Bob grounded radial goal\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],\"nodes\":[{\"mesh\":0,\"name\":\"bryla_obrotowa\"}],\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0,\"NORMAL\":1,\"TEXCOORD_0\":2},\"material\":0,\"mode\":4}]}]}");
  JSONArray rgb=new JSONArray();for(int i=0;i<6;i+=2)rgb.put(linear(cmd.color.substring(i,i+2)));rgb.put(1);
  doc.put("materials",new JSONArray().put(new JSONObject().put("name","rgb_"+cmd.color).put("pbrMetallicRoughness",new JSONObject().put("baseColorFactor",rgb).put("roughnessFactor",.65).put("metallicFactor",0))));
  JSONArray acc=new JSONArray();for(int i=0;i<3;i++){JSONObject a=new JSONObject().put("bufferView",0).put("byteOffset",i*12).put("componentType",5126).put("count",N*3).put("type",i==2?"VEC2":"VEC3");if(i==0)a.put("min",GlbFit062.array(g.low)).put("max",GlbFit062.array(g.high));acc.put(a);}
  doc.put("accessors",acc).put("bufferViews",new JSONArray().put(new JSONObject().put("buffer",0).put("byteOffset",0).put("byteLength",g.b.capacity()).put("byteStride",32).put("target",34962))).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",g.b.capacity())));
  byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+g.b.capacity();ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(g.b.capacity()).putInt(0x004e4942).put(g.b.array());byte[] data=out.array();File f=File.createTempFile("radial-goal-",".glb",cache);
  try{GlbFit062.write(f,data);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(f)){GlbScene060.inspect(in.getChannel(),null,null,m);}
   need(m.triangles==N&&Math.abs(m.dims[0]-2*R)<1e-6&&Math.abs(m.dims[1]-H)<1e-6&&Math.abs(m.dims[2]-2*R)<1e-6);
   JSONArray profile=new JSONArray();for(double[] row:p)profile.put(GlbFit062.array(row));
   JSONObject report=new JSONObject().put("profile_m",profile).put("dimensions_m",GlbFit062.array(m.dims)).put("triangles",N).put("sectors",S).put("volume_m3",volume).put("edge_manifold",true).put("solid_capped",true).put("color_srgb",cmd.color).put("model_invoked",false).put("glb_sha256",ArtifactPhoto.sha(data));
   GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(g.triangles,"iso",null);ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",data);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}r.archive=bytes.toByteArray();r.answer=String.format(Locale.ROOT,"Utworzyłem pełną bryłę obrotową lokalnie: średnica maks. %.1f cm, wysokość %.1f cm, %d trójkątów. Sprawdziłem wymiary, objętość i zamknięte krawędzie. Kolor #%s, prosty materiał PBR, podgląd geometrii oraz rzeczywisty GLB w ZIP.",m.dims[0]*100,m.dims[1]*100,N,cmd.color);return r;
  }finally{f.delete();}
 }
}
