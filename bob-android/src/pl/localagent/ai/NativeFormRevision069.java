package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Contextual typed form schema revision. Never writes the previous source or installed data. */
final class NativeFormRevision069{
 static final Pattern LEAD=Pattern.compile("(?iu)^(?:(?:bob|a|ale|to|teraz|prosz[eę]|no to)[ ,]+){0,5}(?:(?:czy )?(?:możesz|mozesz|mógłbyś|moglbys|mogłabyś|moglabys|dasz radę|dasz rade) )?(?:(?:mi|dla mnie) )?");
 static final Pattern ADD=Pattern.compile("(?iu)^(?:dodaj|dodać|dodac) (?:mi )?(?:do (?:tego )?formularza )?pol(?:e|a) (?:o nazwie )?(.+)$");
 static final Pattern REMOVE=Pattern.compile("(?iu)^(?:usuń|usun|usunąć|usunac|wykreśl|wykresl) (?:mi )?(?:z (?:tego )?formularza )?pole (.+)$");
 static final Pattern RENAME=Pattern.compile("(?iu)^(?:(?:zmień|zmien|zmienić|zmienic) (?:mi )?nazwę pola|(?:zmień|zmien|zmienić|zmienic) (?:mi )?nazwe pola|przemianuj (?:mi )?pole|nazwij (?:mi )?pole) (.+?) na (.+)$");
 static final Pattern TYPE=Pattern.compile("(?iu)^(?:(?:zmień|zmien|zmienić|zmienic|ustaw|ustawić|ustawic) (?:mi )?(?:typ|rodzaj) pola|(?:zmień|zmien|ustaw) (?:mi )?pole) (.+?) na (tekst|tekstowe|liczba|liczbę|liczbe|liczbowe|data|datę|date|datowe|typ tekst|typ liczba|typ data)$");
 static final Pattern HINT=Pattern.compile("(?iu)^(?:dodaj|dodać|dodac|usuń|usun|usunąć|usunac|wykreśl|wykresl|zmień|zmien|zmienić|zmienic|przemianuj|nazwij|ustaw|ustawić|ustawic) (?:mi )?(?:(?:do|z) (?:tego )?formularza|pole|pola|nazwę pola|nazwe pola|typ pola|rodzaj pola|nazwę formularza|nazwe formularza|formularz)\\b");
 static final Pattern EXTRA=Pattern.compile("\\b(?:dodaj\\w*|usun\\w*|wykresl\\w*|zmien\\w*|przemianuj\\w*|nazwij\\w*|ustaw\\w*|wyslij\\w*|przeslij\\w*|udostepnij\\w*|opublikuj\\w*|wrzuc\\w*|github\\w*|nadpisz\\w*|zbuduj\\w*|skompiluj\\w*|przygotuj\\w*|apk|zainstal\\w*|wgraj\\w*|wykonaj\\w*|uruchom\\w*|pobierz\\w*|synchroniz\\w*|zapisz\\w*|potem|nastepnie)\\b");
 static final String HOLD="Nie potwierdziłem jednej dokładnej zmiany pól formularza. Mogę dodać lub usunąć pole, zmienić jego nazwę lub typ (tekst, liczba, data). Nie budowałem APK ani nie zmieniałem poprzedniej aplikacji.";
 static final String NO_DATA="To osobna wersja źródeł z innym identyfikatorem pakietu. Nie przenosi automatycznie zapisanych wpisów z poprzedniej aplikacji. Poprzedni wynik pozostaje w historii; niczego nie nadpisałem ani nie skompilowałem.";
 static final String UNCHANGED="Ta zmiana nie zmienia schematu formularza. Zachowałem poprzedni plik; nie przygotowałem nowej wersji ani nie kompilowałem.";
 static final String BAD_SOURCE="Nie potwierdziłem zachowanego formularza lub jego schematu. Nie przygotowałem zmienionych źródeł ani APK.";

 static final Pattern NA=Pattern.compile("(?iu)\\s+na\\s+");
 static final class Command {final String kind,left,right;Command(String k,String l,String r){kind=k;left=l;right=r;} }
 static Command request(String text,JSONObject prior){
  if(!NativeFormIntent069.active(prior)||text==null||text.trim().isEmpty()||text.length()>350)return null;
  String clean=LEAD.matcher(text.trim().replaceAll("[ .!?]+$","")).replaceFirst("");
  String[] kinds={"rename","type","remove","add"};Pattern[] patterns={RENAME,TYPE,REMOVE,ADD};
  for(int i=0;i<patterns.length;i++){
   Matcher m=patterns[i].matcher(clean);if(m.matches()){
    String left=m.group(1),right=m.groupCount()>1?m.group(2):null;
    if(AppIntent069.secret(text)||EXTRA.matcher(NativeFormIntent069.fold(left)).find()||right!=null&&EXTRA.matcher(NativeFormIntent069.fold(right)).find())return new Command("hold",null,null);
    return new Command(kinds[i],left,right);
   }
  }
  return HINT.matcher(clean).lookingAt()?new Command("hold",null,null):null;
 }
 static String unquote(String text)throws Exception{
  String s=text.trim();
  if(s.length()>=2&&((s.startsWith("\"")&&s.endsWith("\""))||(s.startsWith("'")&&s.endsWith("'"))||(s.startsWith("„")&&s.endsWith("”"))||(s.startsWith("«")&&s.endsWith("»"))))s=s.substring(1,s.length()-1).trim();
  s=s.replaceAll("[\\p{Z}\\s]+"," ");if(!NativeFormIntent069.LABEL_RE.matcher(s).matches())throw new IllegalArgumentException(HOLD);return s;
 }
 static int locate(JSONArray a,String label)throws Exception{
  String wanted=NativeFormIntent069.fold(unquote(label));int hit=-1;
  for(int i=0;i<a.length();i++)if(wanted.equals(NativeFormIntent069.fold(a.getJSONObject(i).getString("label")))){if(hit!=-1)throw new IllegalArgumentException(HOLD);hit=i;}
  if(hit<0)throw new IllegalArgumentException(HOLD);return hit;
 }
 static final class Rename {final int index;final String label;Rename(int i,String l){index=i;label=l;}}
 static Rename rename(JSONArray a,String left,String right)throws Exception{
  String original=left+" na "+right;Matcher m=NA.matcher(original);ArrayList<Rename> options=new ArrayList<>();
  while(m.find())try{options.add(new Rename(locate(a,original.substring(0,m.start())),unquote(original.substring(m.end()))));}catch(Exception invalid){}
  if(options.size()!=1)throw new IllegalArgumentException(HOLD);return options.get(0);
 }
 static final class Result {final JSONArray fields;final String change;final boolean changed;Result(JSONArray f,String c,boolean b){fields=f;change=c;changed=b;}}
 static Result apply(JSONArray old,Command cmd)throws Exception{
  JSONArray previous=NativeForm069.checked(old),next=new JSONArray(previous.toString());String change;
  switch(cmd.kind){
   case "add":{
    JSONArray add=NativeFormIntent069.fieldsParse(cmd.left);for(int i=0;i<add.length();i++)next.put(add.getJSONObject(i));
    change="Dodano: "+NativeFormIntent069.body(add)+".";break;
   }
   case "remove":{
    int i=locate(next,cmd.left);JSONObject removed=next.getJSONObject(i);JSONArray kept=new JSONArray();for(int j=0;j<next.length();j++)if(j!=i)kept.put(next.getJSONObject(j));next=kept;
    change="Usunięto pole "+removed.getString("label")+" w nowym formularzu.";break;
   }
   case "rename":{
    Rename r=rename(next,cmd.left,cmd.right);JSONObject oldField=next.getJSONObject(r.index);
    JSONArray edited=NativeFormIntent069.fieldsParse(r.label+" ("+oldField.getString("type")+")");if(edited.length()!=1)throw new IllegalArgumentException(HOLD);
    next.put(r.index,edited.getJSONObject(0));change="Zmieniono nazwę pola "+oldField.getString("label")+" na "+r.label+".";break;
   }
   case "type":{
    int i=locate(next,cmd.left);JSONObject f=next.getJSONObject(i);String word=NativeFormIntent069.fold(cmd.right).replaceFirst("^typ ","");
    String type=Arrays.asList("tekst","tekstowe").contains(word)?"tekst":Arrays.asList("liczba","liczbe","liczbowe").contains(word)?"liczba":Arrays.asList("data","date","datowe").contains(word)?"data":null;
    if(type==null)throw new IllegalArgumentException(HOLD);
    next.put(i,new JSONObject().put("label",f.getString("label")).put("type",type));change="Zmieniono typ pola "+f.getString("label")+" na "+type+".";break;
   }
   default:throw new IllegalArgumentException(HOLD);
  }
  next=NativeForm069.checked(next);
  if(NativeFormIntent069.sameFields(previous,next))return new Result(previous,UNCHANGED,false);
  if(NativeForm069.packageName(previous).equals(NativeForm069.packageName(next)))throw new IllegalArgumentException(HOLD);
  return new Result(next,change,true);
 }
}
