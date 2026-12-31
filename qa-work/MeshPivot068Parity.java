package pl.localagent.ai;
import java.io.*;
public class MeshPivot068Parity{
 public static void main(String[] args)throws Exception{
  double[] low={.3,.3,-.06},high={1.3,1.1,.06},d=MeshPivot068.delta(low,high,"left");
  if(Math.abs(d[0]-.3)>1e-8||Math.abs(d[1]-.7)>1e-8||d[2]!=0)throw new AssertionError();
  d=MeshPivot068.delta(low,high,"bottom");if(Math.abs(d[0]-.8)>1e-8||Math.abs(d[1]-.3)>1e-8||d[2]!=0)throw new AssertionError();
  double[] m={2,0,0,0,0,1.5,0,0,0,0,1,0,1,2,3,1},p=MeshPivot068.point(m,d);if(Math.abs(p[0]-2.6)>1e-8||Math.abs(p[1]-2.45)>1e-8||p[2]!=3)throw new AssertionError();
  BufferedReader in=new BufferedReader(new InputStreamReader(System.in,"UTF-8"));String line;
  while((line=in.readLine())!=null){String[] cmd=MeshPivot068.request(line);System.out.println(cmd==null?"null":String.join("|",cmd));}
 }
}
