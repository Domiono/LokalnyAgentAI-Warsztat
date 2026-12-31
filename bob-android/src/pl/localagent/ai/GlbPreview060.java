package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.channels.FileChannel;
import android.graphics.Bitmap;

final class GlbPreview060{
 static final int N=256,MAX_PIXELS=12000000;
 static final int BG=0xff1c2229;
 static final String BAD="Nie przygotowałem podglądu. Wymagany statyczny GLB z osadzoną geometrią trójkątów, bez skinningu, morphów i kompresji geometrii; limit 20 tys. trójkątów oraz budżet renderowania.";
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)(?:pokaż|pokaz|wyświetl|wyswietl)\\s+(?:(kolorowy|teksturowany)\\s+)?(?:podgląd|podglad|model)\\s+(?:modelu\\s+)?GLB\\s+(?:w|z)\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.glb)(?:\\s+(z przodu|z boku|z tyłu|z tylu|z góry|z gory))?[?!]?").matcher(text.trim());
  if(!m.matches())return null;
  String v=m.group(3)==null?"":NaturalChat.fold(m.group(3));return new String[]{m.group(2),v.equals("z przodu")?"front":v.equals("z boku")?"side":v.equals("z tylu")?"back":v.equals("z gory")?"top":"iso",m.group(1)==null?"gray":"colored"};
 }
 static double dot(double[] a,double[] b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
 static double[] norm(double[] a){double n=Math.sqrt(dot(a,a));return n>1e-14?new double[]{a[0]/n,a[1]/n,a[2]/n}:new double[3];}
 static double[] cross(double[] a,double[] b){return new double[]{a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]};}
 static double[] sub(double[] a,double[] b){return new double[]{a[0]-b[0],a[1]-b[1],a[2]-b[2]};}
 static double edge(double[] a,double[] b,double x,double y){return (b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]);}
 static final class Result{final byte[] png;final String answer;Result(byte[] p,String a){png=p;answer=a;}}
 static Result build(FileChannel ch,String view,boolean colored)throws Exception{
  List<double[][]> triangles=new ArrayList<>();List<GlbBaseColor060.Face> surfaces=colored?new ArrayList<>():null;GlbScene060.inspect(ch,triangles,surfaces);byte[] png=raster(triangles,view,surfaces);
  String label=view.equals("front")?"z przodu":view.equals("side")?"z boku":view.equals("back")?"z tyłu":view.equals("top")?"z góry":"ukośny";
  String detail=colored?"Kolor z baseColorFactor i osadzonych PNG, uproszczone oświetlenie i najbliższa próbka UV; bez pełnego PBR i animacji.":"Uproszczone cieniowanie bez tekstur, materiałów i animacji.";return new Result(png,"Podgląd rzeczywistej geometrii GLB: "+triangles.size()+" trójkątów, widok "+label+". "+detail+" Oryginał bez zmian.");
 }
 static byte[] raster(List<double[][]> triangles,String view,List<GlbBaseColor060.Face> surfaces)throws IOException{return raster(triangles,view,surfaces,0);}
 static byte[] raster(List<double[][]> triangles,String view,List<GlbBaseColor060.Face> surfaces,double sharedSpan)throws IOException{
  if(surfaces!=null&&triangles.size()!=surfaces.size())throw new IOException(BAD);
  if(triangles.isEmpty()||triangles.size()>20000)throw new IOException(BAD);
  double[] rz=norm(view.equals("front")?new double[]{0,0,1}:view.equals("side")?new double[]{1,0,0}:view.equals("back")?new double[]{0,0,-1}:view.equals("top")?new double[]{0,1,0}:new double[]{1.7,1.15,2.4});
  double[] rx=norm(cross(view.equals("top")?new double[]{0,0,-1}:new double[]{0,1,0},rz)),ry=cross(rz,rx);
  List<double[][]> projected=new ArrayList<>();double xmin=Double.POSITIVE_INFINITY,xmax=Double.NEGATIVE_INFINITY,ymin=Double.POSITIVE_INFINITY,ymax=Double.NEGATIVE_INFINITY;
  for(double[][] t:triangles){double[][] p=new double[3][3];for(int i=0;i<3;i++){p[i]=new double[]{dot(t[i],rx),-dot(t[i],ry),dot(t[i],rz)};xmin=Math.min(xmin,p[i][0]);xmax=Math.max(xmax,p[i][0]);ymin=Math.min(ymin,p[i][1]);ymax=Math.max(ymax,p[i][1]);}projected.add(p);}
  double span=Math.max(Math.max(xmax-xmin,ymax-ymin),sharedSpan);if(!Double.isFinite(span)||span<1e-12)throw new IOException(BAD);
  double scale=(N-32)/span,cx=(xmin+xmax)/2,cy=(ymin+ymax)/2;
  double[] depth=new double[N*N];Arrays.fill(depth,Double.NEGATIVE_INFINITY);int[] rgb=new int[N*N];Arrays.fill(rgb,BG);
  int budget=0,drawn=0;double[] light=norm(new double[]{-.4,.65,1});
  for(int j=0;j<triangles.size();j++){
   double[][] t=triangles.get(j),p=projected.get(j);for(double[] row:p){row[0]=(row[0]-cx)*scale+N/2.;row[1]=(row[1]-cy)*scale+N/2.;}double[] a=p[0],b=p[1],c=p[2];
   double area=edge(a,b,c[0],c[1]);if(Math.abs(area)<1e-8)continue;
   int x0=Math.max(0,(int)Math.floor(Math.min(a[0],Math.min(b[0],c[0])))),x1=Math.min(N-1,(int)Math.ceil(Math.max(a[0],Math.max(b[0],c[0]))));
   int y0=Math.max(0,(int)Math.floor(Math.min(a[1],Math.min(b[1],c[1])))),y1=Math.min(N-1,(int)Math.ceil(Math.max(a[1],Math.max(b[1],c[1]))));
   budget+=(x1-x0+1)*(y1-y0+1);if(budget>MAX_PIXELS)throw new IOException(BAD);
   double[] normal=norm(cross(sub(t[1],t[0]),sub(t[2],t[0])));if(dot(normal,rz)<0)for(int i=0;i<3;i++)normal[i]=-normal[i];
   double l=.35+.65*Math.max(0,dot(new double[]{dot(normal,rx),dot(normal,ry),dot(normal,rz)},light));int color=0xff000000|((int)Math.round(186*l)<<16)|((int)Math.round(210*l)<<8)|(int)Math.round(226*l);
   for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
    double u=edge(b,c,x+.5,y+.5)/area,v=edge(c,a,x+.5,y+.5)/area,w=1-u-v;if(Math.min(u,Math.min(v,w))<-1e-9)continue;
    double z=u*a[2]+v*b[2]+w*c[2];int i=y*N+x;if(z>depth[i]){depth[i]=z;rgb[i]=surfaces==null?color:GlbBaseColor060.color(surfaces.get(j),u,v,w,l);drawn++;}
   }
  }
  if(drawn==0)throw new IOException(BAD);
  double threshold=2/scale;
  for(int y=1;y<N-1;y++)for(int x=1;x<N-1;x++){int i=y*N+x;double z=depth[i];if(!Double.isFinite(z))continue;
   boolean edge=(Double.isFinite(depth[i-1])&&z-depth[i-1]>threshold)||(Double.isFinite(depth[i+1])&&z-depth[i+1]>threshold)||(Double.isFinite(depth[i-N])&&z-depth[i-N]>threshold)||(Double.isFinite(depth[i+N])&&z-depth[i+N]>threshold);
   if(edge){int c=rgb[i];rgb[i]=0xff000000|((int)Math.round(((c>>16)&255)*.66)<<16)|((int)Math.round(((c>>8)&255)*.66)<<8)|(int)Math.round((c&255)*.66);}
  }
  Bitmap image=Bitmap.createBitmap(rgb,N,N,Bitmap.Config.ARGB_8888);
  try{ByteArrayOutputStream out=new ByteArrayOutputStream();if(!image.compress(Bitmap.CompressFormat.PNG,100,out))throw new IOException(BAD);return out.toByteArray();}finally{image.recycle();}
 }
}
