package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import org.json.*;
final class AxialBore068 {
 static final String BAD="Nie utworzyłem jednej bryły z otworem na wylot. Podaj wysokość i średnicę zewnętrzną oraz wewnętrzną. Dla zmiennego profilu podaj na każdej kolejnej wysokości obie średnice lub oba promienie, od 0 cm. Otwór musi być otwarty na obu końcach, a ścianka mieć co najmniej 2 mm. Nie zgaduję brakujących danych.";
 static final String N=RadialGoal068.N;
 static final Pattern HEAD=Pattern.compile("^(?:(?:prosze|teraz)[, ]+)*(?:zrob|stworz|zbuduj|wymodeluj|chce|chcialbym|chcialabym|potrzebuje) (?:mi )?(?:(?:model(?:u)? 3d|model(?:u)?) )?(rure|rury|tuleje|tulei|bryle obrotowa(?: 3d)? z otworem na wylot|bryly obrotowej(?: 3d)? z otworem na wylot)(?: 3d)?(?= |[.,:;]|$)");
 static final Pattern DIM=Pattern.compile("(wysokosc|wysokosci|dlugosc|dlugosci|srednica|srednicy|promien|promieniu|promienia)(?: (zewnetrzna|zewnetrznej|zewnetrzny|zewnetrznym|zewnetrznego|wewnetrzna|wewnetrznej|wewnetrzny|wewnetrznym|wewnetrznego))? "+N+" cm");
 static final Pattern ROW=Pattern.compile("(?:na wysokosci|wysokosc) "+N+" cm(?:,? (?:ma|jest))?[, ]+?(srednica|promien) zewnetrzn(?:a|y) "+N+" cm(?:,? i | oraz |, )(?:srednica |promien )?wewnetrzn(?:a|y) "+N+" cm");
 static final Pattern ELIDE=Pattern.compile("(wewnetrzn(?:a|ej|y|ym|ego)|zewnetrzn(?:a|ej|y|ym|ego)) "+N+" cm");
 static final int S=RadialGoal068.S;
 static class Cmd{double[][] p;String color;Cmd(){this(new double[0][],"9ca0a6");}Cmd(double[][] p,String c){this.p=p;color=c;}}
 static Cmd request(String text){
  if(text==null||text.length()>1200)return null;String t=NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  Matcher h=HEAD.matcher(t);if(!h.find()||GlbTube064.request(text)!=null)return null;
  String kind=h.group(1),body=t.substring(h.end()).replaceAll("^[ .,:;]+|[ .,:;]+$",""),color="9ca0a6";Matcher m=RadialGoal068.COLOR.matcher(body);
  if(m.find()){color=m.group(1);body=body.substring(0,m.start()).replaceAll("[ ,.;]+$","");}
  List<double[]> p=new ArrayList<>();
  if(kind.contains("bryl")){
   for(String row:body.split("[.;](?=\\s|$)\\s*",-1)){m=ROW.matcher(row);if(!m.matches())return new Cmd();
    if(row.contains("promien wewn")&&!m.group(2).equals("promien")||row.contains("srednica wewn")&&!m.group(2).equals("srednica"))return new Cmd();
    p.add(new double[]{RadialGoal068.cm(m.group(1)),RadialGoal068.radius(m.group(2),m.group(3)),RadialGoal068.radius(m.group(2),m.group(4))});
   }
  }else{
   body=body.replaceFirst("^(?:o |ma )","");String last=null;Map<String,Double> values=new HashMap<>();
   while(!body.isEmpty()){
    m=DIM.matcher(body);String key;double v;
    if(m.lookingAt()){String k=m.group(1),qual=m.group(2);if(k.startsWith("wysok")||k.startsWith("dlug")){if(qual!=null)return new Cmd();key="h";v=RadialGoal068.cm(m.group(3));}
     else{if(qual==null)return new Cmd();key=qual.startsWith("wewn")?"inner":"outer";v=RadialGoal068.radius(k,m.group(3));last=k;}
    }else{m=ELIDE.matcher(body);if(!m.lookingAt()||last==null)return new Cmd();key=m.group(1).startsWith("wewn")?"inner":"outer";v=RadialGoal068.radius(last,m.group(2));}
    if(values.containsKey(key))return new Cmd();values.put(key,v);body=body.substring(m.end());if(body.isEmpty())break;
    Matcher sep=RadialGoal068.SEP.matcher(body);if(!sep.lookingAt())return new Cmd();body=body.substring(sep.end());
   }
   if(values.size()!=3||!values.containsKey("h")||!values.containsKey("outer")||!values.containsKey("inner"))return new Cmd();
   p.add(new double[]{0,values.get("outer"),values.get("inner")});p.add(new double[]{values.get("h"),values.get("outer"),values.get("inner")});
  }
  return new Cmd(p.toArray(new double[0][]),color);
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static double frustum(double[] a,double[] b,int k){return a[k]*a[k]+a[k]*b[k]+b[k]*b[k];}
 static GlbFit062.Result build(File cache,Cmd cmd)throws Exception{
  double[][] p=cmd.p;int L=p.length;need(L>=2&&L<=12&&p[0][0]==0&&cmd.color.matches("[a-f0-9]{6}"));double R=0,H=p[L-1][0],expect=0,minBore=Double.POSITIVE_INFINITY,minWall=Double.POSITIVE_INFINITY;int N=4*L*S;
  for(int i=0;i<L;i++){double h=p[i][0],ro=p[i][1],ri=p[i][2];need(h>=0&&h<=4&&ri>=.005&&ri<ro&&ro<=2&&ro-ri>=.002-1e-10);R=Math.max(R,ro);minBore=Math.min(minBore,2*ri);minWall=Math.min(minWall,ro-ri);
   if(i>0){double d=h-p[i-1][0];need(d>=.001-1e-10);expect+=d*(frustum(p[i-1],p[i],1)-frustum(p[i-1],p[i],2));}}
  expect*=S*Math.sin(2*Math.PI/S)/6;need(expect>0);
  GlbLathe063.Geometry g=new GlbLathe063.Geometry(N);double[][][][] ring=new double[L][2][S][3];
  for(int i=0;i<L;i++)for(int k=0;k<2;k++)for(int j=0;j<S;j++){double a=2*Math.PI*j/S,r=p[i][k+1];ring[i][k][j]=new double[]{r*Math.cos(a),p[i][0],r*Math.sin(a)};}
  for(int i=0;i<L-1;i++)for(int j=0;j<S;j++){int k=(j+1)%S;for(int z=0;z<2;z++)GlbTube064.quad(g,ring[i][z][j],ring[i+1][z][j],ring[i+1][z][k],ring[i][z][k],z==1,j/(double)S,(j+1)/(double)S,p[i][0]/H,p[i+1][0]/H);}
  for(int i:new int[]{0,L-1})for(int j=0;j<S;j++){int k=(j+1)%S;GlbTube064.quad(g,ring[i][0][j],ring[i][0][k],ring[i][1][k],ring[i][1][j],i!=0,0,1,0,1);}
  Map<String,Integer> edges=new HashMap<>();Map<String,Map<String,Set<String>>> links=new HashMap<>();double volume=0;
  for(double[][] t:g.triangles){double[] v=GlbLathe063.cross(t[1],t[2]);volume+=(t[0][0]*v[0]+t[0][1]*v[1]+t[0][2]*v[2])/6;
   for(int j=0;j<3;j++){String a=RadialGoal068.key(t[j]),b=RadialGoal068.key(t[(j+1)%3]),c=RadialGoal068.key(t[(j+2)%3]);need(!a.equals(b));edges.put(a+"|"+b,edges.getOrDefault(a+"|"+b,0)+1);SolidBoolean067.addLink(links,a,b,c);}
  }
  need(g.b.position()==g.b.capacity()&&Math.abs(volume-expect)<=Math.max(1e-9,expect*1e-6)&&links.size()-edges.size()/2+N==0);
  for(Map.Entry<String,Integer> e:edges.entrySet()){String[] z=e.getKey().split("\\|");need(e.getValue()==1&&edges.getOrDefault(z[1]+"|"+z[0],0)==1);}
  for(Map<String,Set<String>> link:links.values()){for(Set<String> a:link.values())need(a.size()==2);Set<String> seen=new HashSet<>();ArrayDeque<String> todo=new ArrayDeque<>();String start=link.keySet().iterator().next();todo.add(start);seen.add(start);while(!todo.isEmpty())for(String v:link.get(todo.remove()))if(seen.add(v))todo.add(v);need(seen.size()==link.size());}
  JSONObject doc=new JSONObject("{\"asset\":{\"version\":\"2.0\",\"generator\":\"Bob independent axial bore\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],\"nodes\":[{\"mesh\":0,\"name\":\"bryla_z_otworem\"}],\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0,\"NORMAL\":1,\"TEXCOORD_0\":2},\"material\":0,\"mode\":4}]}]}");
  JSONArray rgb=new JSONArray();for(int i=0;i<6;i+=2)rgb.put(RadialGoal068.linear(cmd.color.substring(i,i+2)));rgb.put(1);
  doc.put("materials",new JSONArray().put(new JSONObject().put("name","rgb_"+cmd.color).put("pbrMetallicRoughness",new JSONObject().put("baseColorFactor",rgb).put("roughnessFactor",.65).put("metallicFactor",0))));
  JSONArray acc=new JSONArray();for(int i=0;i<3;i++){JSONObject a=new JSONObject().put("bufferView",0).put("byteOffset",i*12).put("componentType",5126).put("count",N*3).put("type",i==2?"VEC2":"VEC3");if(i==0)a.put("min",GlbFit062.array(g.low)).put("max",GlbFit062.array(g.high));acc.put(a);}
  doc.put("accessors",acc).put("bufferViews",new JSONArray().put(new JSONObject().put("buffer",0).put("byteOffset",0).put("byteLength",g.b.capacity()).put("byteStride",32).put("target",34962))).put("buffers",new JSONArray().put(new JSONObject().put("byteLength",g.b.capacity())));
  byte[] j=doc.toString().getBytes(StandardCharsets.UTF_8);int pad=(4-j.length%4)%4,total=28+j.length+pad+g.b.capacity();ByteBuffer out=ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN);out.putInt(0x46546c67).putInt(2).putInt(total).putInt(j.length+pad).putInt(0x4e4f534a).put(j);for(int i=0;i<pad;i++)out.put((byte)32);out.putInt(g.b.capacity()).putInt(0x004e4942).put(g.b.array());byte[] data=out.array();File f=File.createTempFile("axial-bore-",".glb",cache);
  try{GlbFit062.write(f,data);GlbScene060.Metrics m=new GlbScene060.Metrics();try(FileInputStream in=new FileInputStream(f)){GlbScene060.inspect(in.getChannel(),null,null,m);}
   need(m.triangles==N&&Math.abs(m.dims[0]-2*R)<1e-6&&Math.abs(m.dims[1]-H)<1e-6&&Math.abs(m.dims[2]-2*R)<1e-6);
   JSONArray profile=new JSONArray();for(double[] row:p)profile.put(GlbFit062.array(row));
   JSONObject report=new JSONObject().put("profile_m",profile).put("dimensions_m",GlbFit062.array(m.dims)).put("triangles",N).put("sectors",S).put("volume_m3",volume).put("edge_manifold",true).put("vertex_manifold",true).put("genus",1).put("open_ends",true).put("min_bore_diameter_m",minBore).put("min_radial_wall_m",minWall).put("color_srgb",cmd.color).put("model_invoked",false).put("glb_sha256",ArtifactPhoto.sha(data));
   GlbFit062.Result r=new GlbFit062.Result();r.png=GlbPreview060.raster(g.triangles,"iso",null);ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(ZipOutputStream zip=new ZipOutputStream(bytes)){GlbFit062.zip(zip,"model.glb",data);GlbFit062.zip(zip,"preview.png",r.png);GlbFit062.zip(zip,"report.json",report.toString().getBytes(StandardCharsets.UTF_8));}r.archive=bytes.toByteArray();r.answer=String.format(Locale.ROOT,"Utworzyłem jedną bryłę obrotową z otworem na wylot: %d trójkątów, najmniejsza średnica otworu %.2f cm, najmniejsza grubość promieniowa ścianki %.2f cm. Sprawdziłem objętość i zamkniętą geometrycznie powierzchnię materiału, oba końce otwarte. Rzeczywisty GLB i podgląd w ZIP; bez obliczeń wytrzymałości lub szczelności fizycznej.",N,minBore*100,minWall*100);return r;
  }finally{f.delete();}
 }
}
