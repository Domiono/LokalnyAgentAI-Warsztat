package pl.localagent.ai;
public final class TestCodingProfile049{
 public static void main(String[] args){
  long low=(long)(4.5*1073741824L),mid=(long)(6.4*1073741824L),high=9L*1073741824L;
  if(CodingProfilePolicy.fits(ModelProfiles.CODE_FOUR,low)||!CodingProfilePolicy.fits(ModelProfiles.CODE_FOUR,mid)||CodingProfilePolicy.fits(ModelProfiles.SEVEN,mid))throw new AssertionError();
  if(CodingProfilePolicy.choose(mid,false,true)!=ModelProfiles.CODE_FOUR||CodingProfilePolicy.choose(high,false,true)!=ModelProfiles.SEVEN||CodingProfilePolicy.choose(high,true,true)!=ModelProfiles.CODE_FOUR)throw new AssertionError();
  if(!CodingProfilePolicy.installed(ModelProfiles.CODE_FOUR,true,2497281120L)||CodingProfilePolicy.installed(ModelProfiles.CODE_FOUR,true,2497281119L))throw new AssertionError();
  System.out.println("PASS: optional exact-size 4B, 6.2 GiB gate, retain installed 7B alternative");
 }
}
