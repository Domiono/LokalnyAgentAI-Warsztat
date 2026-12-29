package pl.localagent.ai;
import java.util.*;
final class TestProjectRange053{
 public static void main(String[] args){
  String[] req=ProjectReadPolicy.command("Pokaż wiersze 100–105 w pliku main.py");
  if(!Arrays.equals(req,new String[]{"range","main.py","100","105"}))throw new AssertionError(Arrays.toString(req));
  StringBuilder data=new StringBuilder();for(int i=1;i<=150;i++)data.append(i==103?"api_key = \"synthetic_TEST_ONLY\"":"# line "+i).append("\n");
  String out=ProjectReadPolicy.range("main.py",data.toString(),100,105);
  if(!out.contains("100: # line 100")||!out.contains("105: # line 105")||out.contains("99: # line 99")||out.contains("106: # line 106")||!out.contains("103: [ukryto")||out.contains("synthetic_TEST_ONLY"))throw new AssertionError(out);
  if(!ProjectReadPolicy.range("main.py",data.toString(),151,151).contains("ma 150 wierszy"))throw new AssertionError("end");
  boolean denied=false;try{ProjectReadPolicy.validateRange(1,41);}catch(IllegalArgumentException e){denied=true;}if(!denied)throw new AssertionError("invalid");
  System.out.println("PASS range beyond first 40, exact original line numbers, secret scrub, bound and EOF");
 }
}
