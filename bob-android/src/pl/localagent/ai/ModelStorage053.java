package pl.localagent.ai;
import java.io.File;
import java.nio.file.Files;
import java.util.Locale;
final class ModelStorage053{
 static boolean request(String text){
  String t=NaturalChat.fold(text).replaceFirst("(?<![ .!?])[ .!?]+$","");
  return java.util.Arrays.asList("ile miejsca zajmuja modele","pokaz miejsce zajmowane przez modele","sprawdz miejsce na modele","ile miejsca na dysku zajmuja modele","pokaz zapisane modele").contains(t);
 }
 static String bytes(long n){return String.format(Locale.ROOT,"%d B (%.2f GB)",n,n/1e9);}
 static String report(File root){
  long total=0;StringBuilder rows=new StringBuilder();
  for(ModelProfiles p:new ModelProfiles[]{ModelProfiles.THREE,ModelProfiles.FOUR,ModelProfiles.CODE_FOUR,ModelProfiles.SEVEN,ModelProfiles.BIELIK_SMALL,ModelProfiles.BIELIK_LARGE,ModelProfiles.BIELIK_COMPACT}){
   File f=new File(root,p.filename);if(!f.isFile()||Files.isSymbolicLink(f.toPath()))continue;long n=f.length();total+=n;rows.append("\n• ").append(p.name).append(": ").append(bytes(n)).append("; ").append(n==p.size?"rozmiar zgodny (bez SHA)":"rozmiar niezgodny").append(".");
  }
  for(ModelProfiles p:new ModelProfiles[]{ModelProfiles.THREE,ModelProfiles.FOUR,ModelProfiles.CODE_FOUR,ModelProfiles.SEVEN,ModelProfiles.BIELIK_SMALL,ModelProfiles.BIELIK_LARGE,ModelProfiles.BIELIK_COMPACT}){
   File partial=ModelTransfer065.partial(new File(root,p.filename));
   if(partial.isFile()&&!Files.isSymbolicLink(partial.toPath())){long n=partial.length();total+=n;rows.append("\n• Częściowe pobieranie ").append(p.name).append(": ").append(bytes(n)).append(".");}
  }
  File part=new File(root,"model.partial");if(part.isFile()&&!Files.isSymbolicLink(part.toPath())){long n=part.length();total+=n;rows.append("\n• Częściowe pobieranie: ").append(bytes(n)).append(".");}
  String free=String.format(Locale.ROOT,"%.2f GB",root.getUsableSpace()/1e9);
  return "Modele zapisane na dysku w katalogu Bob: "+bytes(total)+".\nWolne miejsce na urządzeniu: "+free+"."+(rows.length()==0?"\nNie znaleziono zapisanych modeli.":rows.toString())+"\nTo rozmiary plików, nie zużycie RAM-u. Nie uruchomiłem, nie pobrałem ani nie usunąłem plików.";
 }
}
