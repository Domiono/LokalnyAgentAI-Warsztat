package pl.localagent.ai;
public final class TestCodingProfilePolicy {
 public static void main(String[] args){
  if(!CodingProfilePolicy.temporary("programming",true,true)||!CodingProfilePolicy.temporary("diagnosis",true,true))throw new AssertionError();
  for(String t:new String[]{"chat","route","writing","model3d","image","material","status"})if(CodingProfilePolicy.temporary(t,true,true))throw new AssertionError(t);
  if(CodingProfilePolicy.temporary("programming",true,false)||CodingProfilePolicy.temporary("programming",false,true))throw new AssertionError();
  if(!CodingProfilePolicy.installed(true,4683073536L)||CodingProfilePolicy.installed(false,4683073536L)||CodingProfilePolicy.installed(true,100L))throw new AssertionError();
  if(CodingProfilePolicy.fits((long)(4.5*1024*1024*1024))||CodingProfilePolicy.fits(7L*1024*1024*1024)||!CodingProfilePolicy.fits(9L*1024*1024*1024))throw new AssertionError();
  System.out.println("PASS: explicit coding intent only, project selected, verified exact-size file, conservative RAM gate");
 }
}
