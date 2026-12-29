package pl.localagent.ai;
public final class TestBielikProfiles{
 public static void main(String[] args){
  for(ModelProfiles p:new ModelProfiles[]{ModelProfiles.BIELIK_SMALL,ModelProfiles.BIELIK_LARGE}){if(!ModelProfiles.preview(p.filename)||ModelProfiles.qwen3(p.filename)||ModelProfiles.byFile(p.filename)!=p||!ModelProfiles.selected(p.filename,true).equals(p.filename))throw new AssertionError("Bielik preview");}
  if(ModelProfiles.BIELIK_SMALL.size!=1699568288L||ModelProfiles.BIELIK_LARGE.size!=5061215424L||!ModelProfiles.BIELIK_SMALL.sha.equals("014fc8a22eb85c557e395476071bacd14dd8c8a69dedb96e5dd17e8bb7cee9c3")||!ModelProfiles.BIELIK_LARGE.sha.equals("77eafc61197b394566939c7963c66861bb284eec6b183c56f5e531116b724aa6"))throw new AssertionError("exact official data");
  if(!ModelProfiles.qwen3(ModelProfiles.FOUR.filename)||ModelProfiles.preview(ModelProfiles.SEVEN.filename))throw new AssertionError("legacy behavior");
  System.out.println("PASS exact official Bielik model bytes, SHA, persistent selection and preview separation.");
 }
}
