package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;

final class ArtifactIntent065 {
 static final String BAD="Nie potwierdziłem lokalnego pomiaru. Sprawdź nazwę i format pliku w bieżącym projekcie.";
 static final String HOLD="Nie ma aktualnego wyboru pomiaru tego pliku w bieżącym projekcie.";
 static final Pattern PATH=Pattern.compile("(?<![A-Za-z0-9_./-])([A-Za-z0-9_./-]{1,160}\\.[A-Za-z0-9]{1,8})(?![A-Za-z0-9_/-]|\\.[A-Za-z0-9_])");
 static final Pattern LEAD=Pattern.compile("^(?:(?:bob|prosze)[ ,]+)?(?:czy|ile|jak(?:a|i|ie)|jak duzo|chcialbym wiedziec|chcialabym wiedziec|sprawdz,? czy|powiedz,? ile)\\b");
 static final Pattern BLOCK=Pattern.compile("(?:\\b(?:usun\\w*|skasuj|rozpakuj|wyslij|uruchom|zainstaluj|pobierz|zmien|napraw|popraw|edytuj|nadpisz|zapisz|konwertuj|internet|github|wykonaj|nie sprawdzaj)\\b|https?://|www\\.|[;:\\n\\r])");
 static final class Cmd{String path;List<String> kinds;boolean ambiguous;Cmd(String p,List<String> k,boolean a){path=p;kinds=k;ambiguous=a;}}
 static boolean cue(String q,String pattern){return Pattern.compile(pattern).matcher(q).find();}
 static Cmd request(String text){
  if(text==null||text.length()>300||PersonalMemory.sensitive(text)||!ProjectReadPolicy.scrub(text).equals(text))return null;
  String t=NaturalChat.fold(text);if(!LEAD.matcher(t).lookingAt()||BLOCK.matcher(t).find())return null;
  Matcher m=PATH.matcher(text);if(!m.find())return null;String path=m.group(1),q=NaturalChat.fold(text.substring(0,m.start())+" "+text.substring(m.end()));if(m.find())return null;
  String ext=path.substring(path.lastIndexOf('.')+1).toLowerCase(Locale.ROOT);ArrayList<String> k=new ArrayList<>();
  if(cue(q,"\\b(?:sha-?256|sum[ae] kontroln\\w*|skrot kryptograficzn\\w*)\\b"))k.add("hash");
  if(ext.equals("csv")&&cue(q,"\\b(?:kolumn\\w*|wiersz\\w*|rekord\\w*|struktur\\w*|separator\\w*)\\b")&&!cue(q,"\\b(?:suma|sume|sredni\\w*|policz|minimum|maksimum)\\b"))k.add("csvstructure");
  if(ext.equals("json")&&cue(q,"\\b(?:powtarz\\w*|duplik\\w*|zdubl\\w*|podwojn\\w*)\\b")&&cue(q,"\\b(?:klucz\\w*|pol[aeu])\\b"))k.add("json");
  if(ext.equals("glb")){
   boolean dims=cue(q,"\\b(?:wymiar\\w*|wysokosc\\w*|szerokosc\\w*|glebokosc\\w*|granic\\w*)\\b"),metrics=cue(q,"\\b(?:trojkat\\w*|wierzcholk\\w*|material\\w*|animac\\w*|tekstur\\w*|metadane|ile siatek)\\b");
   if(dims)k.add("glb");if(metrics)k.add("glbmeta");
   if(!dims&&!metrics&&cue(q,"\\b(?:rozmiar\\w*|wielkosc\\w*)\\b"))return new Cmd(path,Arrays.asList("glb","glbmeta"),true);
  }
  if(ext.equals("png")&&cue(q,"\\b(?:wymiar\\w*|rozdzielczosc\\w*|piksel\\w*|pamiec\\w*|rozmiar\\w*)\\b"))k.add("png");
  if(ext.equals("wav")&&cue(q,"\\b(?:przester\\w*|probk\\w*|zakres\\w*|trwa|dlugosc\\w*|kanal\\w*|szczyt\\w*|hz|glosnosc\\w*)\\b"))k.add("wav");
  if(ext.equals("zip")&&cue(q,"\\b(?:sciezk\\w*|wpis\\w*|katalog\\w*|metadane|kompresj\\w*)\\b"))k.add("zip");
  return k.isEmpty()?null:new Cmd(path,k,false);
 }
 static Cmd choice(String text,JSONObject a,String project){
  if(a==null||!"artifact_intent065".equals(a.optString("kind")))return null;
  Matcher m=Pattern.compile("(?:wybieram |pomiar )?([1-2])[.!?]*").matcher(NaturalChat.fold(text).replaceAll("\\s+"," "));
  if(!m.matches())return null;
  String path=a.optString("path");if(project==null||!project.equals(a.optString("project"))||!path.matches("(?i)[A-Za-z0-9_./-]{1,160}\\.glb"))return new Cmd("",Collections.emptyList(),false);
  return new Cmd(path,Collections.singletonList(m.group(1).equals("1")?"glb":"glbmeta"),false);
 }
 static String label(String kind){switch(kind){case "csvstructure":return "strukturę CSV";case "json":return "powtarzające się klucze JSON";case "glbmeta":return "metadane GLB (m.in. trójkąty, materiały i animacje)";case "glb":return "wymiary lokalnych siatek GLB";case "png":return "nagłówek PNG i szacunek RGBA8";case "wav":return "dane PCM, czas i próbki na granicy zakresu WAV";case "zip":return "katalog centralny ZIP bez rozpakowania";case "hash":return "sumę SHA-256";default:throw new IllegalArgumentException(BAD);}}
}
