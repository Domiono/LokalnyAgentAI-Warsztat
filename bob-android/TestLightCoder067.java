package pl.localagent.ai;
public final class TestLightCoder067{
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 public static void main(String[] args){
  long gib=1073741824L;
  check(CodingProfilePolicy.required067(ModelProfiles.THREE)>=4*gib,"measured margin");
  check(!CodingProfilePolicy.fits(ModelProfiles.THREE,4*gib-1)&&CodingProfilePolicy.fits(ModelProfiles.THREE,4*gib),"4 GiB gate");
  check(CodingProfilePolicy.choose067(5*gib,true,true,true)==ModelProfiles.THREE,"5 GiB fallback despite stronger installed");
  check(CodingProfilePolicy.choose067(5*gib,false,false,true)==ModelProfiles.THREE,"installed 3B only");
  check(CodingProfilePolicy.choose067(5*gib,false,false,false)==ModelProfiles.CODE_FOUR,"no implicit install");
  check(CodingProfilePolicy.choose067(4*gib-1,false,false,true)==ModelProfiles.CODE_FOUR,"do not load under margin");
  check(CodingProfilePolicy.choose067(9*gib,true,true,true)==ModelProfiles.CODE_FOUR,"stronger retained");
  check(CodingProfilePolicy.choose067(9*gib,false,true,true)==ModelProfiles.SEVEN,"7B retained if only stronger");
  check(CodingProfilePolicy.installed(ModelProfiles.THREE,true,2104932800L)&&!CodingProfilePolicy.installed(ModelProfiles.THREE,true,2104932799L),"exact pinned size");
  check(ModelProfiles.THREE.sha.equals("724fb256bec1ff062b2f65e4569e871ad2e95ab2a3989723d1769c54294730b7"),"exact pinned SHA");
  System.out.println("PASS lightweight 3B selection, conservative 4GiB floor, stronger preference, no implicit download, pinned exact size/hash");
 }
}
