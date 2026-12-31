package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.channels.FileChannel;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
final class GlbVisualCompare062{
 static final String BAD="Nie przygotowałem porównania wizualnego. Wymagam dwóch różnych statycznych GLB z lokalną geometrią trójkątów, bez skinningu/morphów i kompresji.";
 static String[] request(String t){Matcher m=Pattern.compile("(?iu)(?:porównaj|porownaj|zestaw)\\s+wizualnie\\s+modele\\s+GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+(?:i|oraz|z)\\s+([A-Za-z0-9_./-]{1,160}\\.glb)(?:\\s+(z przodu|z boku|z góry|z gory))?[?!]?").matcher(t.trim());if(!m.matches())return null;String v=m.group(3)==null?"":NaturalChat.fold(m.group(3));return new String[]{m.group(1),m.group(2),v.equals("z przodu")?"front":v.equals("z boku")?"side":v.equals("z gory")?"top":"iso"};}
 static double span(List<double[][]> ts,String view){
  double[] rz=GlbPreview060.norm(view.equals("front")?new double[]{0,0,1}:view.equals("side")?new double[]{1,0,0}:view.equals("top")?new double[]{0,1,0}:new double[]{1.7,1.15,2.4});
  double[] rx=GlbPreview060.norm(GlbPreview060.cross(view.equals("top")?new double[]{0,0,-1}:new double[]{0,1,0},rz)),ry=GlbPreview060.cross(rz,rx);
  double loX=Double.POSITIVE_INFINITY,hiX=Double.NEGATIVE_INFINITY,loY=loX,hiY=hiX;
  for(double[][] t:ts)for(double[] p:t){double x=GlbPreview060.dot(p,rx),y=GlbPreview060.dot(p,ry);loX=Math.min(loX,x);hiX=Math.max(hiX,x);loY=Math.min(loY,y);hiY=Math.max(hiY,y);}return Math.max(hiX-loX,hiY-loY);
 }
 static GlbPreview060.Result compare(FileChannel a,FileChannel b,String[] spec)throws Exception{
  List<double[][]> x=new ArrayList<>(),y=new ArrayList<>();GlbScene060.inspect(a,x,null);GlbScene060.inspect(b,y,null);
  if(x.isEmpty()||y.isEmpty())throw new IOException(BAD);
  double s=Math.max(span(x,spec[2]),span(y,spec[2]));byte[] p=GlbPreview060.raster(x,spec[2],null,s),q=GlbPreview060.raster(y,spec[2],null,s);
  int n=GlbPreview060.N,w=n*2+8;int[] rgb=new int[w*n];Arrays.fill(rgb,0xff525860);
  Bitmap left=BitmapFactory.decodeByteArray(p,0,p.length),right=BitmapFactory.decodeByteArray(q,0,q.length);
  try{if(left==null||right==null||left.getWidth()!=n||right.getWidth()!=n||left.getHeight()!=n||right.getHeight()!=n)throw new IOException(BAD);
   left.getPixels(rgb,0,w,0,0,n,n);right.getPixels(rgb,n+8,w,0,0,n,n);
  }finally{if(left!=null)left.recycle();if(right!=null)right.recycle();}
  Bitmap board=Bitmap.createBitmap(rgb,w,n,Bitmap.Config.ARGB_8888);byte[] result;
  try{ByteArrayOutputStream out=new ByteArrayOutputStream();if(!board.compress(Bitmap.CompressFormat.PNG,100,out))throw new IOException(BAD);result=out.toByteArray();}finally{board.recycle();}
  return new GlbPreview060.Result(result,"Porównanie geometrii GLB w tej samej skali: lewa "+spec[0]+" ("+x.size()+" trójkątów), prawa "+spec[1]+" ("+y.size()+" trójkątów). Oba modele centrowane osobno; ten sam widok i przelicznik metrów na piksele. Bez tekstur, animacji i oceny FPS. Oryginały bez zmian.");
 }
}
