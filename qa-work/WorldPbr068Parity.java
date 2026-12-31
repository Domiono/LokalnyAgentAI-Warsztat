package pl.localagent.ai;
import java.io.*;
public class WorldPbr068Parity{
 public static void main(String[] args)throws Exception{
  double[][] pos={{0,0,0},{2,0,0},{2,1.5,0},{0,1.5,0}},uv={{0,0},{1,0},{1,1},{0,1}};int[] ids={0,1,2,0,2,3};
  double[] s=WorldPbr068.metric(pos,uv,ids);if(s[0]!=2||s[1]!=1.5)throw new AssertionError();
  for(double[] row:uv){row[0]*=8;row[1]*=6;}
  s=WorldPbr068.metric(pos,uv,ids);if(s[0]!=.25||s[1]!=.25)throw new AssertionError();
  uv[2][0]+=1;try{WorldPbr068.metric(pos,uv,ids);throw new AssertionError("shear accepted");}catch(IOException ok){}
  BufferedReader in=new BufferedReader(new InputStreamReader(System.in,"UTF-8"));String line;
  while((line=in.readLine())!=null){String[] cmd=WorldPbr068.request(line);System.out.println(cmd==null?"null":String.join("|",cmd));}
 }
}
