package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.zip.*;
import org.json.*;
/** Exact local procedural map PNG/edge check, no generation. */
final class PbrVerify054{
 static final String[] NAMES={"basecolor.png","normal.png","roughness.png","height.png"};
 static final int CAP=6*1024*1024;
 static boolean requested(String text){return Arrays.asList("sprawdz ostatni material pbr","sprawdz zapisane mapy pbr","zweryfikuj ostatnia teksture pbr").contains(NaturalChat.fold(text).replaceFirst("[ ?!.]+$",""));}
 static byte[] read(File dir,String name,int cap)throws Exception{
  File f=new File(dir,name);if(!f.isFile()||!f.getCanonicalFile().getParentFile().equals(dir.getCanonicalFile()))throw new IOException("Niedostępna mapa.");
  try(InputStream in=new FileInputStream(f)){return ArtifactPhoto.readBounded(in,cap);}
 }
 static boolean map(byte[] raw,int n,int channels)throws Exception{
  if(raw.length<45||raw.length>CAP||!Arrays.equals(Arrays.copyOf(raw,8),new byte[]{(byte)137,80,78,71,13,10,26,10}))throw new IOException("PNG");
  ByteBuffer b=ByteBuffer.wrap(raw);if(b.getInt(8)!=13||b.getInt(12)!=0x49484452||b.getInt(16)!=n||b.getInt(20)!=n||raw[24]!=8||raw[25]!=(channels==3?2:0)||raw[26]!=0||raw[27]!=0||raw[28]!=0)throw new IOException("Format");
  CRC32 crc=new CRC32();crc.update(raw,12,17);if((int)crc.getValue()!=b.getInt(29))throw new IOException("CRC");
  int pos=33;boolean ended=false,had=false;ByteArrayOutputStream data=new ByteArrayOutputStream();
  while(pos+12<=raw.length){
   int size=b.getInt(pos),kind=b.getInt(pos+4);long end=(long)pos+12+size;if(size<0||end>raw.length)throw new IOException("Chunk");
   crc.reset();crc.update(raw,pos+4,size+4);if((int)crc.getValue()!=b.getInt((int)end-4))throw new IOException("CRC");
   if(kind==0x49444154&&!ended){had=true;data.write(raw,pos+8,size);}
   else if(kind==0x49454e44&&size==0&&had&&end==raw.length){ended=true;break;}
   else throw new IOException("Niekanoniczny generator PNG");
   pos=(int)end;
  }
  if(!ended)throw new IOException("Niepełny PNG");int stride=n*channels+1,expected=n*stride;
  byte[] pixels=new byte[expected+1];Inflater inf=new Inflater();int count=0;
  try{inf.setInput(data.toByteArray());while(!inf.finished()&&count<pixels.length){int k=inf.inflate(pixels,count,pixels.length-count);if(k==0)break;count+=k;}
   if(count!=expected||!inf.finished()||inf.getRemaining()!=0)throw new IOException("Dane PNG");}
  finally{inf.end();}
  boolean same=true;
  for(int y=0;y<n;y++){int p=y*stride;if(pixels[p]!=0)throw new IOException("Filtr");for(int c=0;c<channels;c++)if(pixels[p+1+c]!=pixels[p+stride-channels+c])same=false;}
  for(int i=1;i<stride;i++)if(pixels[i]!=pixels[expected-stride+i])same=false;
  return same;
 }
 static String latest(JSONArray history,File root,File previews){
  for(int i=history.length()-1;i>=0;i--){
   JSONObject row=history.optJSONObject(i);if(row==null)continue;if(row.optBoolean("context_reset",false))break;if(!"assistant".equals(row.optString("role")))continue;
   JSONObject anchor=row.optJSONObject("anchor");if(anchor==null||!"material".equals(anchor.optString("kind")))continue;
   try{
    String id=row.optString("material_id");if(!id.matches("[0-9a-f-]{36}"))throw new IOException("Id");
    File dir=new File(root,id);if(!dir.isDirectory()||!dir.getCanonicalFile().getParentFile().equals(root.getCanonicalFile()))throw new IOException("Katalog");
    JSONObject report=new JSONObject(new String(read(dir,"report.json",65536),StandardCharsets.UTF_8));JSONObject recipe=report.getJSONObject("recipe");
    Object dim=recipe.get("resolution");if(!(dim instanceof Integer))throw new IOException("Rozdzielczość");int n=(Integer)dim;if(n!=256&&n!=512&&n!=1024)throw new IOException("Rozdzielczość");
    JSONArray names=report.getJSONArray("maps");if(names.length()!=4)throw new IOException("Mapy");
    int seams=0;for(int j=0;j<4;j++){if(!NAMES[j].equals(names.getString(j)))throw new IOException("Mapy");byte[] raw=read(dir,NAMES[j],CAP);if(j==0){String image=row.optString("image");if(!ChatMedia.validName(image)||!image.equals(ArtifactPhoto.sha(raw)+".png")||!Arrays.equals(raw,read(previews,image,CAP)))throw new IOException("Podgląd");}if(map(raw,n,j<2?3:1))seams++;}
    return "Materiał PBR "+n+" × "+n+": 4/4 map poprawnych strukturalnie, "+seams+"/4 z identycznymi przeciwległymi krawędziami.\nOdczyt zapisanego wyniku; bez ponownego generowania. Nie oceniam automatycznie wyglądu ani działania materiału w silniku.";
   }catch(Exception e){return "Nie potwierdziłem kompletności lub integralności ostatnich map PBR. Nie wygenerowałem nowych.";}
  }
  return "Nie ma zapisanego materiału PBR do sprawdzenia w bieżącej historii.";
 }
}
