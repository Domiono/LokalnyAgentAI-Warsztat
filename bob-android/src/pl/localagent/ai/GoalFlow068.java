package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.io.IOException;
import org.json.*;
/** Bounded local-first goal -> plan -> verified tools -> explicit recovery.
 * This is a staged foundation, not a general autonomous model. */
final class GoalFlow068{
 static final int MAX_TARGETS=6,MAX_STEPS=6;
 static final String SCOPE_KEY="goal_flow_scope068",MIXED="Nie rozpocząłem planu: opis łączy lokalny odczyt ze zmianą, uruchomieniem lub wysłaniem danych. Mogę najpierw sprawdzić pliki bez zmian.",HOLD="Nie potwierdziłem kompletnego, bezpiecznego planu lokalnego. Podaj dokładne nazwy i oczekiwany wynik; niczego jeszcze nie odczytałem.",LIMIT="Wybierz od jednego do sześciu plików i maksymalnie sześć podstawowych pomiarów. Nie zaczynam niepełnego planu.",GAP="To wyniki ograniczonych lokalnych odczytów, nie pełne potwierdzenie poprawności ani test działania programu. Nie uruchomiłem, nie rozpakowałem, nie wysłałem i nie zmieniłem plików.",RETRY="Nie mam potwierdzonego przerwanego planu tego celu w bieżącym projekcie.",BUSY="Istnieje przerwany lokalny plan. Aby zachować jego potwierdzone wyniki, napisz „Wznów plan” albo „Odrzuć lokalny plan”.";
 static final Map<String,String> MODES=new HashMap<>();
 static{MODES.put("health","podstawowa kontrola struktury/metadanych");MODES.put("dimensions","wymiary obrazu lub lokalnych siatek");MODES.put("structure","struktura danych CSV/JSON");MODES.put("hash","SHA-256 każdego pliku");MODES.put("metadata","metadane pliku");MODES.put("audio","cyfrowy pomiar próbek i przesterowań");}
 static final Pattern READ=Pattern.compile("\\b(?:sprawdz\\w*|obejrz\\w*|ocen\\w*|przeanaliz\\w*|zweryfik\\w*|czy|wiedziec|wiedz\\w*|jakie|ile|kontrol\\w*|poprawn\\w*|w porzadku|co(?:s)? nie tak)\\b");
 static final Pattern INSPECT=Pattern.compile("\\b(?:sprawdz\\w*|obejrz\\w*|ocen\\w*|przeanaliz\\w*|zweryfik\\w*|kontrol\\w*|poprawn\\w*|w porzadku|co(?:s)? nie tak|uszkodz\\w*|wymiar\\w*|rozdzielczosc\\w*|sha-?256|sum\\w* kontroln\\w*|struktur\\w*|metadan\\w*|przester\\w*|probk\\w*)\\b");
 static final Pattern ADVICE=Pattern.compile("\\b(?:co zrobic[ ,]+zeby|jak zrobic[ ,]+zeby|co to jest|na przyklad|przykladow\\w*|w tekscie|napisz zdanie|wyjasnij pojecie|czym sie rozni\\w* format\\w*|jak wyglada\\w* format\\w*)\\b"),RUNTIME=Pattern.compile("\\b(?:podczas pracy|podczas uruchomienia|czy dziala\\w* w grze|test dzialania|jak dziala\\w* w silniku)\\b"),SECOND=Pattern.compile("(?:[,;]\\s*|\\b(?:i|oraz|potem|nastepnie|a pozniej)\\s+)(?:(?:od razu|potem|tez|takze)\\s+)*(?:napisz|zrob|stworz|wygeneruj)\\b");
 static final Pattern LOCAL=Pattern.compile("\\b(?:plik\\w*|projek\\w*|folder\\w*|obraz\\w*|zdjeci\\w*|dzwiek\\w*|model\\w*|tekstur\\w*)\\b"),PLURAL=Pattern.compile("\\b(?:pliki|plikow|plikami|plikach|obu|obydwu|kilka|paru|wszystkie|moje|nasze|te dwa|te trzy)\\b");
 static final Pattern WRITE=Pattern.compile("\\b(?:usun\\w*|skasuj\\w*|nadpisz\\w*|zapisz\\w*|uruchom\\w*|wyslij\\w*|opublikuj\\w*|zainstaluj\\w*|pobierz\\w*|przenies\\w*|edytuj\\w*|napraw\\w*|zmien\\w*|generuj\\w*|wygeneruj\\w*|stworz\\w*|utworz\\w*|rozpakuj\\w*|wyeksportuj\\w*|wykonaj\\w*)\\b");
 static final Pattern EXTERNAL=Pattern.compile("https?://|\\b(?:github|internet|online|przegladark\\w*)\\b"),COMPARE=Pattern.compile("\\b(?:porown\\w*|czy sa takie same|taka sama|ten sam rozmiar|roznic\\w*|identyczn\\w*)\\b"),UNSUPPORTED=Pattern.compile("\\b(?:podsumuj|sum\\w* kolumn\\w*|sredni\\w*|minimum|maksimum|najwieksz\\w*|najmniejsz\\w*|oblicz|policz|statystyk\\w*)\\b"),NEGATED=Pattern.compile("\\b(?:niczego nie zmieniaj|nic nie zmieniaj|nie zmieniaj(?: plikow)?|nie zapisuj(?: plikow)?|bez (?:zmian|zapisu|modyfikacji|uruchamiania)|tylko odczyt|bez (?:rozpakowywania|wysylania|publikowania))\\b");
 static final Pattern COMPARISON_REF=Pattern.compile("\\b(?:porown\\w*|zgodn\\w*|oczekiwan\\w*|referencyjn\\w*|wzorcow\\w*|taka\\s+sama)\\b"),HASH_CUE=Pattern.compile("\\b(?:sha-?256|sum\\w*\\s+kontroln\\w*)\\b"),NONREAD=Pattern.compile("\\b(?:gdyby\\w*|jesli|jezeli|czy\\s+mozna|w\\s+przyszlosci|jak\\s+(?:moge|mozna|powinienem)|projektowanie|projektuj|tworze|stworzyc|wygenerowac|narysowac|fotorealist\\w*|poradz|doradz|inspiracj\\w*)\\b"),PRIVATE_PATH=Pattern.compile("(?:hasl[oa]|kod(?:y)?[_ .-]*dostep|klucz[_ .-]*prywatn|dane[_ .-]*logowania)"),HEX_LITERAL=Pattern.compile("(?<![a-fA-F0-9])[a-fA-F0-9]{64}(?![a-fA-F0-9])");
 static class Goal{String mode,reason,expected;List<String> targets,formats;List<String> paired=Collections.emptyList();Goal(String m,List<String> t,List<String> f,String r){mode=m;targets=t;formats=f;reason=r;}}
 static class Step{String kind,requested,path,expected;Step(String k,String r,String p){kind=k;requested=r;path=p;}}
 static class Resolution{String path;List<String> choices;Resolution(String p,List<String> c){path=p;choices=c;}}
 static final String AUTO_FIELD="auto_targets068",FAMILY_OPTIONS="family_options068",FAMILY_CHOICE="family_choice_source068";
 static final Pattern AUTO_SCOPE=Pattern.compile("\\b(?:w (?:tym |wybranym |biezacym )(?:projekcie|folderze)|z (?:tego |wybranego |biezacego )(?:projektu|folderu))\\b");
 static final Pattern AUTO_NONREAD=Pattern.compile("\\b(?:czy moge|czy mam|czy warto|czy potrafi\\w*|czy umiem|nadaj\\w*|obslug\\w*|wyglad\\w*|naturaln\\w*|w przyszlosci|kiedys|hipotetycz\\w*|teoretycz\\w*|gdybym|gdybys|jeslibym|jak uzyc|co to znaczy)\\b");
 static final Pattern AUTO_OBSERVABLE=Pattern.compile("\\b(?:plik\\w*|wymiar\\w*|rozdzielczosc\\w*|sha-?256|sum\\w* kontroln\\w*|struktur\\w*|metadan\\w*|przester\\w*|probk\\w*)\\b");
 interface TypeInventory{List<String> unique(List<String> formats)throws Exception;}
 interface Resolver{Resolution locate(String path)throws Exception;}
 interface Scope{boolean valid()throws Exception;}
 interface ScopeStore{String load()throws Exception;void save(String raw)throws Exception;void clear()throws Exception;}
 interface RepairDuplicate{String review(String path,int count)throws Exception;}
 static class Host{
  String project;Resolver resolver;TypeInventory inventory,familyInventory;ReadonlyBatch065.Reader reader;Scope scope;GoalRunner068.Store checkpoint;ScopeStore scopeStore,preference,workflow;GoalRevision068.PairWriter revisionWriter;RepairDuplicate repairDuplicate;WavTrimFollow068.Host wavHost;GoalRunner068.Cancel cancel;GoalRunner068.Progress progress;
  Host(String p,Resolver r,ReadonlyBatch065.Reader rd,Scope sc,GoalRunner068.Store cp,ScopeStore ss,GoalRunner068.Cancel c,GoalRunner068.Progress pr){project=p;resolver=r;reader=rd;scope=sc;checkpoint=cp;scopeStore=ss;cancel=c;progress=pr;}
 }
 static class Action{Goal goal;String source;List<String> targets;JSONObject fields,keep;String direct,operation;boolean resume;Action(String a,JSONObject k){direct=a;keep=k;}Action(Goal g,String s,List<String> t,JSONObject f,boolean r){goal=g;source=s;targets=t;fields=f;resume=r;}}
 static boolean reportVerified(String kind,String path,String report){
  if(report==null||report.trim().isEmpty()||report.length()>1000||report.contains(ReadonlyBatch065.FAIL))return false;
  switch(kind){
   case "json":return Pattern.compile("^"+Pattern.quote(path)+": Powtórzone klucze w tych samych obiektach JSON: [0-9]+[.]").matcher(report).find();
   case "glb":Matcher m=Pattern.compile("^GLB: potwierdzone wymiary prymitywów ([0-9]+), niepotwierdzone ([0-9]+),").matcher(report);return m.find()&&m.group(1).length()<8&&m.group(2).length()<8&&Integer.parseInt(m.group(1))>0&&Integer.parseInt(m.group(2))==0;
   case "csvstructure":return report.startsWith("CSV: separator ");case "png":return report.startsWith("PNG: ");case "wav":return report.startsWith("WAV PCM 16-bit: ");case "zip":return report.startsWith("ZIP: ");case "glbmeta":return report.startsWith("GLB 2.0: ");case "hash":return report.startsWith("SHA-256 (");default:return false;
  }
 }
 static boolean verifiedExpected(JSONObject step,String report)throws Exception{String expected=step.getJSONObject("args").optString("expected","");if(expected.isEmpty())return true;Matcher m=Pattern.compile("^SHA-256 \\([0-9]+ B\\): ([a-f0-9]{64})\\n").matcher(report);return m.find()&&report.contains(m.group(1).equals(expected)?"\nZgodna z podaną sumą.":"\nNIEZGODNA z podaną sumą.");}
 static String norm(String text){return NaturalChat.fold(text).replaceAll("\\s+"," ").trim();}
 static boolean cue(String t,String r){return Pattern.compile(r).matcher(t).find();}
 static boolean validText(String s){if(s==null||s.isEmpty()||s.length()>1600||PersonalMemory.sensitive(s)||!ProjectReadPolicy.scrub(s).equals(s))return false;for(String p:paths(s))if(PRIVATE_PATH.matcher(NaturalChat.fold(p)).find())return false;for(int i=0;i<s.length();i++){char c=s.charAt(i);if(c<32&&c!='\r'&&c!='\n'&&c!='\t')return false;}return true;}
 static String ext(String p){if(p==null||p.lastIndexOf('.')<0)return "";return p.substring(p.lastIndexOf('.')).toLowerCase(Locale.ROOT);}
 static boolean lexical(String p){
  if(p==null||p.isEmpty()||p.length()>200||p.contains(":")||p.contains("\\")||PersonalMemory.sensitive(p)||!ProjectReadPolicy.scrub(p).equals(p)||PRIVATE_PATH.matcher(NaturalChat.fold(p)).find()||!FileHealth067.MAP.containsKey(ext(p)))return false;
  String[] parts=p.split("/",-1);if(parts.length>8)return false;for(String part:parts){String l=part.toLowerCase(Locale.ROOT);if(part.isEmpty()||part.startsWith(".")||Arrays.asList("node_modules","venv","__pycache__").contains(l)||l.matches(".*(?:secret|credential|password|token|private_key).*"))return false;}return true;
 }
 static List<String> paths(String text){Set<String> out=new LinkedHashSet<>();Matcher m=ArtifactIntent065.PATH.matcher(text);while(m.find())out.add(m.group(1).replaceFirst("[.]+$",""));return new ArrayList<>(out);}
 static String mode(String text){String t=norm(text);List<String> found=new ArrayList<>();
  if(cue(t,"\\b(?:sha-?256|sum\\w* kontroln\\w*|skrot\\w* kryptograficzn\\w*)\\b"))found.add("hash");
  if(cue(t,"\\b(?:wymiar\\w*|rozdzielczosc\\w*|wysokosc\\w*|szerokosc\\w*)\\b"))found.add("dimensions");
  if(cue(t,"\\b(?:struktur\\w*|kolumn\\w*|naglowk\\w*|klucz\\w*)\\b"))found.add("structure");
  if(cue(t,"\\b(?:metadan\\w*|trojkat\\w*|material\\w*|tekstur\\w*|animac\\w*)\\b"))found.add("metadata");
  if(cue(t,"\\b(?:przester\\w*|probk\\w*|clipping|rms|glosnosc\\w*)\\b"))found.add("audio");
  if(found.isEmpty()&&cue(t,"\\b(?:rozmiar\\w*|wielkosc\\w*|ile (?:waz\\w*|zajm\\w*))\\b"))return "clarify";
  return found.size()==1?found.get(0):found.isEmpty()?"health":"clarify";
 }
 static Goal interpret(String text){
  if(text==null||text.trim().isEmpty())return null;String t=norm(text);List<String> ps=paths(text);
  Goal portable=PortableRole069.parse(text);if(portable!=null)return portable;
  String[] named=GoalWorkflowShape068.named(text);String reuse=named==null?GoalWorkflowShape068.tail(text):named[1];
  if(reuse!=null){if(MeasurementFollow067.request(text)!=null)return null;List<String> targets=replyTargets(reuse);if(named==null&&targets!=null&&targets.size()==1)return null;if(!validText(text)||targets==null||targets.size()<2||targets.size()>MAX_TARGETS||(named!=null&&named[0]==null))return new Goal("hold",Collections.emptyList(),Collections.emptyList(),"reuse_scope");return new Goal("reuse",targets,new ArrayList<>(new LinkedHashSet<>(GoalWorkflowShape068.types(targets))),named==null?"":named[0]);}
  // Explicit routines use their own whole-plan validation before general goals.
  if(ProjectRoutines065.request(text)!=null||PortableRoutines067.request(text)!=null)return null;
  boolean comparison=HASH_CUE.matcher(t).find()&&COMPARISON_REF.matcher(t).find();String family=ps.isEmpty()?SemanticFileScope068.infer(text):null;
  if((READ.matcher(t).find()||comparison)&&INSPECT.matcher(t).find())for(String path:ps)if(PRIVATE_PATH.matcher(NaturalChat.fold(path)).find())return new Goal("hold",Collections.emptyList(),Collections.emptyList(),"scope");
  if(IntentCorrections066.request(text)!=null)return null;
  // Explicit bounded batches retain their own validation and dispatch.
  if(ReadonlyBatch065.request(text)!=null)return null;
  Goal grouped=ObservationGroups069.interpret(text);if(grouped!=null)return grouped;
  Goal compound=PairedGoal068.interpret(text);if(compound!=null)return compound;
  if(ADVICE.matcher(t).find()||!(family!=null||(READ.matcher(t).find()||comparison)&&INSPECT.matcher(t).find()&&(ps.size()>=2||comparison&&ps.size()==1||ps.isEmpty()&&LOCAL.matcher(t).find()&&(PLURAL.matcher(t).find()||AUTO_SCOPE.matcher(t).find()))))return null;
  if(NONREAD.matcher(t).find()||text.trim().matches("(?s)^[\"„«`].*"))return new Goal("hold",Collections.emptyList(),Collections.emptyList(),"scope");
  if(ps.isEmpty()&&AUTO_SCOPE.matcher(t).find()&&AUTO_NONREAD.matcher(t).find())return null;
  String q=ArtifactIntent065.PATH.matcher(t).replaceAll(" ");List<String> fmts=new ArrayList<>();
  for(String ext:Arrays.asList(".csv",".json",".png",".wav",".zip",".glb"))if(cue(q,"(?<![a-z0-9])"+ext.substring(1)+"(?![a-z0-9])"))fmts.add(ext);
  if(fmts.isEmpty())for(String p:ps)if(!fmts.contains(ext(p)))fmts.add(ext(p));if(fmts.isEmpty()&&family!=null)fmts.add(SemanticFileScope068.supported(family));
  boolean all=true;for(String p:ps)if(!FileHealth067.MAP.containsKey(ext(p)))all=false;
  if(!ps.isEmpty()&&!all||ps.isEmpty()&&fmts.isEmpty())return null;
  if(FileHash055.request(text)!=null||ReadonlyBatch065.request(text)!=null||JsonSchema056.request(text)!=null||MeasurementFollow067.request(text)!=null||ProjectRoutines065.request(text)!=null||PortableRoutines067.request(text)!=null||IntentRetrieve066.request(text)!=null||ReviewPropose066.request(text)!=null)return null;
  if(family==null&&cue(t,"^(?:sprawdz(?: mi)?|przeanalizuj(?: mi)?) plik\\b"))return null;
  String clean=NEGATED.matcher(t).replaceAll(" ").replaceAll("\\bwykonaj (?:lokalne |podstawowe )?(?:sprawdzenie|analize|kontrole)\\b","sprawdz");
  if(!validText(text)||WRITE.matcher(clean).find()||EXTERNAL.matcher(clean).find()||SECOND.matcher(clean).find()||family!=null&&SemanticFileScope068.mixed(clean))return new Goal("hold",Collections.emptyList(),Collections.emptyList(),"mixed");
  if(ps.size()>MAX_TARGETS)return new Goal("hold",Collections.emptyList(),Collections.emptyList(),"limit");
  for(String p:ps)if(!lexical(p))return new Goal("hold",Collections.emptyList(),Collections.emptyList(),"scope");
  if(comparison){Matcher refs=HEX_LITERAL.matcher(text);List<String> values=new ArrayList<>();while(refs.find())values.add(refs.group().toLowerCase(Locale.ROOT));if(ps.size()!=1||values.size()>1)return new Goal("hold",Collections.emptyList(),Collections.emptyList(),"hash_scope");Goal g=new Goal(values.isEmpty()?"hash_expected":"hash",ps,fmts,"");g.expected=values.isEmpty()?null:values.get(0);return g;}
  boolean unsupported=RUNTIME.matcher(t).find()||UNSUPPORTED.matcher(t).find()&&!HASH_CUE.matcher(t).find(),size=cue(t,"\\b(?:rozmiar\\w*|wielkosc\\w*|ile (?:waz\\w*|zajm\\w*))\\b");
  String mode=unsupported||COMPARE.matcher(t).find()?"clarify":mode(t),reason=unsupported?"unsupported":mode.equals("clarify")&&size&&!COMPARE.matcher(t).find()?"size":"";
  if(reason.equals("size")&&new HashSet<>(fmts).equals(Collections.singleton(".png"))){mode="dimensions";reason="";}
  return new Goal(mode,ps,fmts,reason);
 }
 static List<String> kinds(String mode,String p){
  String ext=ext(p);List<String> base=FileHealth067.MAP.get(ext);if(base==null)return Collections.emptyList();
  switch(mode){
   case "health":return base;
   case "hash":return Arrays.asList("hash");
   case "dimensions":return ext.equals(".png")?Arrays.asList("png"):ext.equals(".glb")?Arrays.asList("glb"):Collections.emptyList();
   case "structure":return ext.equals(".csv")||ext.equals(".json")?base:Collections.emptyList();
   case "audio":return ext.equals(".wav")?Arrays.asList("wav"):Collections.emptyList();
   case "metadata":return ext.equals(".glb")?Arrays.asList("glbmeta"):base;
   default:return Collections.emptyList();
  }
 }
 static List<Step> skeleton(Goal g,List<String> targets){
  if(targets.isEmpty()||targets.size()>MAX_TARGETS)return null;Set<String> types=new HashSet<>();List<Step> out=new ArrayList<>();
  if(g.mode.equals("paired")){if(!targets.equals(g.targets)||g.paired.size()!=targets.size()||g.expected!=null||new HashSet<>(g.paired).size()<2)return null;Set<String> pairs=new HashSet<>();for(int i=0;i<targets.size();i++){String p=targets.get(i),k=g.paired.get(i);if(!PairedGoal068.compatible(k,p)||!pairs.add(k+"\u0000"+p))return null;out.add(new Step(k,p,p));}return out;} 
  for(String p:targets){if(!lexical(p)||!g.formats.isEmpty()&&!g.formats.contains(ext(p)))return null;types.add(ext(p));List<String> ks=kinds(g.mode,p);if(ks.isEmpty())return null;for(String k:ks){Step step=new Step(k,p,p);if(k.equals("hash"))step.expected=g.expected;out.add(step);}}
  if(g.targets.isEmpty()&&!g.formats.isEmpty()&&!types.equals(new HashSet<>(g.formats)))return null;
  return out.size()<=MAX_STEPS?out:null;
 }
 static List<String> replyTargets(String text){
  if(!validText(text))return null;List<String> ps=paths(text);if(ps.isEmpty()||ps.size()>MAX_TARGETS)return null;for(String p:ps)if(!lexical(p))return null;
  String rest=norm(ArtifactIntent065.PATH.matcher(text).replaceAll(" ")).replaceAll("^[ .!?]+|[ .!?]+$","").replaceAll("[,;:!?]+"," ");
  rest=rest.replaceAll("\\b(?:te|ten|to|dwa|trzy|cztery|piec|szesc|pliki|plik|prosze|i|oraz|a|chodzi|o|jest|wlasnie|nazwa|nazwy|sa|mam|podaje|podam|wiec|w|z|dla|sprawdz|sprawdzic|sprawdzmy|najpierw)\\b"," ").trim();return rest.isEmpty()?ps:null;
 }
 static String replyMode(String text){if(!validText(text)||text.length()>120||!paths(text).isEmpty()||WRITE.matcher(norm(text)).find()||EXTERNAL.matcher(norm(text)).find()||ADVICE.matcher(norm(text)).find()||NONREAD.matcher(norm(text)).find()||COMPARE.matcher(norm(text)).find()||text.matches("(?s).*[„”\"«»`].*"))return null;String m=mode(text);if(m.equals("clarify")||m.equals("health")&&!cue(norm(text),"\\b(?:poprawn\\w*|podstawow\\w*|kontrol\\w*|sprawdz\\w* (?:wszystkie|pliki)|czy sa poprawne)\\b"))return null;return m;}
 static boolean autoScope(String raw,Goal g){return raw!=null&&g!=null&&g.targets.isEmpty()&&!g.formats.isEmpty()&&AUTO_SCOPE.matcher(norm(raw)).find()&&(AUTO_OBSERVABLE.matcher(norm(raw)).find()||SemanticFileScope068.infer(raw)!=null)&&!AUTO_NONREAD.matcher(norm(raw)).find()&&!cue(norm(raw),"\\b(?:podfolder\\w*|podkatalog\\w*|w przyszlosci|kiedys|hipotetycz\\w*|teoretycz\\w*|gdybym|gdybys|jeslibym|dwa|dwie|trzy|cztery|piec|szesc|kilka|paru|[2-9])\\b");}
 static boolean autoPrivate(String path){return cue(norm(path),"(?:hasl[oa]|kody[ _-]*dostepowe|dane[ _-]*dostepowe|prywatn[ye][ _-]*klucz|klucz[ey]?[ _-]*api|api[ _-]*key|access[ _-]*key|credential|token|password|secret)");}
 static boolean autoLexical(String path){if(!lexical(path)||autoPrivate(path))return false;for(String part:path.split("/",-1))if(!part.matches("[A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż_ .-]+")||!part.equals(part.trim())||part.endsWith("."))return false;return true;}
 static boolean autoTargetsValid(List<String> value,Goal g){if(value==null||value.isEmpty()||value.size()>MAX_TARGETS)return false;Set<String> exts=new HashSet<>();for(String p:value)if(!autoLexical(p)||!exts.add(ext(p)))return false;return exts.equals(new HashSet<>(g.formats));}
 static JSONObject fields(JSONObject a)throws Exception{JSONObject f=new JSONObject();if(a!=null)for(String k:Arrays.asList("metric_source068","target_source068","overrides068",AUTO_FIELD,FAMILY_OPTIONS,FAMILY_CHOICE,"reuse_record068","reuse_confirm068","reuse_name069",PortableRole069.KEY,GoalRevision068.KEY))if(a.has(k))f.put(k,a.get(k));return f;}
 static JSONObject anchor(String project,String src,String phase,JSONObject fields)throws Exception{
  JSONObject a=new JSONObject().put("kind","project_read").put("project",project).put("goal_flow068",true).put("source068",src).put("phase068",phase);
  for(Iterator<String> it=fields.keys();it.hasNext();){String k=it.next();a.put(k,fields.get(k));}return a;
 }

 static List<String[]> metricOptions(Goal goal,List<String> targets){
  targets=goal.targets;Set<String> exts=new HashSet<>();if(targets.isEmpty())exts.addAll(goal.formats);else for(String p:targets)exts.add(ext(p));
  List<String[]> rows=new ArrayList<>();if(exts.isEmpty()||!FileHealth067.MAP.keySet().containsAll(exts)||goal.reason.equals("unsupported"))return rows;
  if(exts.equals(Collections.singleton(".glb"))){rows.add(new String[]{"dimensions","wymiary lokalnych siatek"});rows.add(new String[]{"metadata","metadane GLB: trójkąty, materiały i animacje"});}
  else if(exts.equals(Collections.singleton(".png")))rows.add(new String[]{"dimensions","rozdzielczość PNG i szacowana pamięć RGBA8"});
  else if(exts.equals(Collections.singleton(".wav")))rows.add(new String[]{"audio","czas, parametry PCM i próbki na granicy zakresu"});
  else if(exts.equals(Collections.singleton(".csv")))rows.add(new String[]{"structure","struktura tabeli: kolumny, wiersze i separator"});
  else if(exts.equals(Collections.singleton(".json")))rows.add(new String[]{"structure","składnia i powtarzające się klucze JSON"});
  else if(exts.equals(Collections.singleton(".zip")))rows.add(new String[]{"health","katalog ZIP bez rozpakowania"});
  else {rows.add(new String[]{"health","podstawowa kontrola każdego formatu (nie test działania)"});if(Arrays.asList(".png",".glb").containsAll(exts))rows.add(new String[]{"dimensions","wymiary obrazów i lokalnych siatek"});}
  if(goal.reason.equals("size")){
   rows.clear();if(!Arrays.asList(".png",".glb").containsAll(exts))return rows;
   if(exts.equals(Collections.singleton(".glb"))){rows.add(new String[]{"dimensions","wymiary lokalnych siatek"});rows.add(new String[]{"metadata","rozmiar zapisanych plików i metadane GLB"});}
   else{rows.add(new String[]{"dimensions","wymiary obrazów i lokalnych siatek"});rows.add(new String[]{"metadata","rozmiar zapisanych plików i podstawowe metadane"});}
  }else rows.add(new String[]{"hash","obliczenie SHA-256 każdego pliku (bez porównania)"});
  if(!targets.isEmpty())rows.removeIf(row->skeleton(new Goal(row[0],goal.targets,goal.formats,""),goal.targets)==null);
  return rows;
 }
 static String metricChoice(String text,Goal goal,List<String> targets){if(text==null)return null;List<String[]> rows=metricOptions(goal,targets);if(GoalMetricPreference068.correctionLike(text)){String choice=GoalMetricPreference068.contrast(text);if(!goal.reason.equals("size")||rows.size()!=2||!validText(text)||choice==null)return null;for(String[] row:rows)if(row[0].equals(choice))return choice;return null;}Matcher m=Pattern.compile("(?:wybieram |wybierz )?([1-3])").matcher(norm(text).replaceFirst("[ .!?]+$",""));if(m.matches()){int i=Integer.parseInt(m.group(1));return i<=rows.size()?rows.get(i-1)[0]:null;}String mode=replyMode(text);for(String[] row:rows)if(row[0].equals(mode))return mode;return null;}
 static String exactExpected(String text){if(text==null)return null;Matcher m=Pattern.compile("(?:oczekiwana(?: suma)?[: ]+)?([a-fA-F0-9]{64})[.!?]?").matcher(text.trim());return m.matches()?m.group(1).toLowerCase(Locale.ROOT):null;}
 static List<String> familyOptions(JSONObject f){JSONArray arr=f.optJSONArray(FAMILY_OPTIONS);if(arr==null||arr.length()>10)return null;List<String> out=new ArrayList<>();for(int i=0;i<arr.length();i++){if(!(arr.opt(i) instanceof String))return null;out.add(arr.optString(i));}return out;}
 static Integer familySelection(String raw){if(raw==null)return null;String t=norm(raw).replaceFirst("[ .!?]+$","");if(t.matches("[1-9]|10"))return Integer.parseInt(t);return FileSelection067.request(raw);}
 static Action restore(JSONArray h,JSONObject a,String project)throws Exception{
  return restore(h,a,project,null);
 }
 static Action restore(JSONArray h,JSONObject a,String project,ScopeStore workflow)throws Exception{
  if(a==null||project==null||!"project_read".equals(a.optString("kind"))||!a.optBoolean("goal_flow068")||!project.equals(a.optString("project")))return null;
  String source=a.optString("source068"),raw=MeasurementFollow067.sourceText(h,source);Goal g=interpret(raw);if(g==null||g.mode.equals("hold"))return null;
  JSONObject f=fields(a);String family=SemanticFileScope068.infer(raw);List<String> options=familyOptions(f);if(f.has(FAMILY_OPTIONS)&&!SemanticFileScope068.validChoices(family,options)||f.has(FAMILY_CHOICE)&&options==null)return null;
  if(g.reason.equals("portable")){for(String k:Arrays.asList("reuse_record068","metric_source068","target_source068",AUTO_FIELD,FAMILY_OPTIONS,FAMILY_CHOICE,"overrides068",GoalRevision068.KEY))if(f.has(k))return null;if(f.has(PortableRole069.KEY)){if(!GoalWorkflowShape068.ACCEPT.contains(GoalWorkflowShape068.norm(MeasurementFollow067.sourceText(h,f.optString(PortableRole069.KEY)))))return null;}else if(!"portable_confirm".equals(a.optString("phase068")))return null;return new Action(g,source,g.targets,f,false);}
  if(f.has(PortableRole069.KEY))return null;
  if(g.mode.equals("reuse")){if(!g.reason.equals(f.optString("reuse_name069","")))return null;JSONObject row=GoalWorkflowShape068.row(workflow,project,g.targets,g.reason.isEmpty()?null:g.reason);if(row==null||!GoalWorkflowShape068.fingerprint(row).equals(f.optString("reuse_record068")))return null;Goal next=GoalWorkflowShape068.goalFor(row,g.targets);if(next==null)return null;if(f.has("reuse_confirm068")){if(!GoalWorkflowShape068.ACCEPT.contains(GoalWorkflowShape068.norm(MeasurementFollow067.sourceText(h,f.optString("reuse_confirm068")))))return null;g=next;}return new Action(g,source,g.targets,f,false);}
  List<String> targets=g.targets;if(f.has("target_source068")){if(f.has(AUTO_FIELD)||options!=null)return null;targets=replyTargets(MeasurementFollow067.sourceText(h,f.optString("target_source068")));if(!g.targets.isEmpty()||targets==null)return null;}
  else if(f.has(AUTO_FIELD)){JSONArray arr=f.optJSONArray(AUTO_FIELD);if(arr==null||arr.length()>MAX_TARGETS||!autoScope(raw,g))return null;targets=new ArrayList<>();for(int i=0;i<arr.length();i++){if(!(arr.get(i) instanceof String))return null;targets.add(arr.getString(i));}if(!autoTargetsValid(targets,g))return null;if(family!=null){if(options==null)return null;Integer index=f.has(FAMILY_CHOICE)?familySelection(MeasurementFollow067.sourceText(h,f.optString(FAMILY_CHOICE))):options.size()==1?Integer.valueOf(1):null;if(index==null||index<1||index>options.size()||targets.size()!=1||!targets.get(0).equals(options.get(index-1)))return null;}}
  if(f.has("metric_source068")){String reply=MeasurementFollow067.sourceText(h,f.optString("metric_source068"));if(g.mode.equals("hash_expected")){String expected=exactExpected(reply);if(expected==null)return null;g=new Goal("hash",g.targets,g.formats,"");g.expected=expected;}else{String m=metricChoice(reply,g,targets);if(m==null)return null;g=new Goal(m,g.targets,g.formats,"");}}
  return new Action(g,source,targets,f,false);
 }
 static Action start(String text,String project)throws Exception{
  Goal g=interpret(text);String legacyError=null;
  try{List<String> existing=NaturalReadPlan066.request(text);if(existing!=null){if(g==null||!(g.mode.equals("paired")||g.mode.equals("hold")&&Arrays.asList("paired_scope","grouped_scope","grouped_limit").contains(g.reason)))return null;NaturalReadPlan066.Plan parsed=NaturalReadPlan066.prepare(existing);legacyError=parsed==null?null:parsed.error;if(!Arrays.asList("grouped_observations","grouped_scope","grouped_limit").contains(g.reason)){if(parsed!=null&&parsed.steps!=null&&parsed.error==null)return null;}}}catch(Exception ignored){}
  if(g==null)return null;
  if(g.mode.equals("hold")){if(Arrays.asList("paired_scope","grouped_scope").contains(g.reason)){if(PoliteRead066.normalize(text).hold)return new Action(PoliteRead066.HOLD,null);return new Action("Nie potwierdziłem każdego żądanego wyniku osobno. Podaj konkretne parametry tych plików; niczego jeszcze nie odczytałem."+(legacyError==null?"":"\n"+legacyError),null);}return new Action(g.reason.equals("mixed")?MIXED:Arrays.asList("limit","grouped_limit").contains(g.reason)?LIMIT:g.reason.equals("hash_scope")?"Podaj jeden plik i oczekiwaną sumę SHA-256 do porównania. Niczego jeszcze nie odczytałem.":HOLD,null);}
  if(project==null)return new Action("Wybierz folder źródeł projektu. "+HOLD,null);
  return new Action(g,TextWorkshop065.digest(text),g.targets,new JSONObject(),false);
 }
 static JSONObject storedScope(ScopeStore store)throws Exception{String raw=store.load();if(raw==null||raw.length()>16000)return null;JSONObject a=new JSONObject(raw);for(Iterator<String> it=a.keys();it.hasNext();)if(!Arrays.asList("kind","project","goal_flow068","source068","plan_sha068","metric_source068","target_source068","overrides068",AUTO_FIELD,FAMILY_OPTIONS,FAMILY_CHOICE,"reuse_record068","reuse_confirm068","reuse_name069",PortableRole069.KEY,GoalRevision068.KEY).contains(it.next()))return null;return a;}
 static boolean orphanedStatus(JSONArray h,JSONObject saved)throws Exception{
  if(saved==null||h.length()==0)return false;JSONObject last=h.optJSONObject(h.length()-1);if(last==null||!"user".equals(last.optString("role"))||last.optBoolean("context_reset"))return false;
  String hash=TextWorkshop065.digest(last.optString("content"));for(String k:Arrays.asList("source068","metric_source068","target_source068",FAMILY_CHOICE,"reuse_confirm068",PortableRole069.KEY))if(hash.equals(saved.optString(k)))return true;
  JSONObject rev=saved.optJSONObject(GoalRevision068.KEY);if(rev!=null&&hash.equals(rev.optString("confirm_sha")))return true;
  JSONArray pairs=saved.optJSONArray("overrides068");if(pairs!=null)for(int i=0;i<pairs.length();i++){JSONObject p=pairs.optJSONObject(i);if(p!=null&&hash.equals(p.optString("source")))return true;}return false;
 }
 static boolean explicitResume(String text){return text!=null&&Arrays.asList("wznow plan","wznow lokalny plan","ponow nieudane kroki","powtorz niepotwierdzone kroki").contains(norm(text).replaceFirst("[ .!?]+$",""));}
 static Action request(JSONArray h,JSONObject a,String text,String project,ScopeStore store)throws Exception{
  return request(h,a,text,project,store,null);
 }
 static Action request(JSONArray h,JSONObject a,String text,String project,ScopeStore store,ScopeStore workflow)throws Exception{
  String t=norm(text).replaceFirst("[ .!?]+$","");
  if(GoalSelectiveRecheck069.looks(text)){
   if(GoalSelectiveRecheck069.parse(text)==null||a==null)return new Action(GoalSelectiveRecheck069.HOLD,a);
   Action task=new Action((Goal)null,text,Collections.emptyList(),new JSONObject(),false);task.operation="goal_selective_recheck";task.keep=a;return task;
  }
  if(a!=null&&GoalSelectiveRecheck069.KEY.equals(a.optString("kind"))&&GoalConclusion068.request(text)){
   Action task=new Action((Goal)null,text,Collections.emptyList(),new JSONObject(),false);task.operation="selective_conclusion";task.keep=a;return task;
  }
  if(GoalAcceptance069.looks(text)){
   if(GoalAcceptance069.parse(text)==null||a==null||!Arrays.asList("done","paused").contains(a.optString("phase068"))&&!GoalSelectiveRecheck069.KEY.equals(a.optString("kind")))return new Action(GoalAcceptance069.HOLD,a);
   Action task=new Action((Goal)null,text,Collections.emptyList(),new JSONObject(),false);task.operation="goal_acceptance";task.keep=a;return task;
  }
  if(GoalRecheck069.request(text)&&(a!=null&&a.optBoolean("goal_flow068")||t.contains("plan"))){Action task=new Action((Goal)null,"",Collections.emptyList(),new JSONObject(),false);task.operation="recheck_goal";task.keep=a;return task;}
  String export=PortableRole069.exportName(text);if(export!=null){if(!validText(text))return new Action(HOLD,null);Action task=new Action((Goal)null,"",Collections.emptyList(),new JSONObject().put("name069",export),false);task.operation="export_portable_role";return task;}
  String[] namedAction=GoalWorkflowShape068.nameAction(text);
  if(namedAction!=null){if(namedAction[1]==null||!validText(text))return new Action("Nieprawidłowa nazwa sposobu.",null);Action task=new Action((Goal)null,"",Collections.emptyList(),new JSONObject().put("name069",namedAction[1]),false);task.operation=namedAction[0].equals("learn")?"learn_shape":namedAction[0].equals("replace")?"replace_named":"forget_named";task.keep=a;return task;}
  if(t.equals("pokaz nazwane sposoby sprawdzania")){Action task=new Action((Goal)null,"",Collections.emptyList(),new JSONObject(),false);task.operation="list_named";return task;}
  if(GoalWorkflowShape068.LEARN.contains(t)||GoalWorkflowShape068.FORGET.contains(t)){Action task=new Action((Goal)null,"",Collections.emptyList(),new JSONObject(),false);task.operation=GoalWorkflowShape068.LEARN.contains(t)?"learn_shape":"forget_shape";task.keep=a;return task;}
  if(t.equals("zapomnij wybor pomiaru")){Action reset=new Action((Goal)null,"",Collections.emptyList(),new JSONObject(),false);reset.operation="forget_preference";return reset;}
  boolean explicitResume=explicitResume(text);
  boolean discard=Arrays.asList("odrzuc lokalny plan","odrzuc przerwany plan").contains(t);JSONObject saved=storedScope(store);
  if(discard&&saved!=null){Action out=new Action("",null);out.operation="discard";return out;}
  if(explicitResume&&saved!=null){Action r=restore(h,saved,project,workflow);if(r==null)return new Action(RETRY,null);r.resume=true;return r;}
  if(TaskStatus067.request(text)&&orphanedStatus(h,saved)){Action restored=restore(h,saved,project,workflow);if(restored!=null){restored.operation="status_checkpoint";restored.keep=saved;return restored;}}
  if(a==null||!a.optBoolean("goal_flow068"))return start(text,project);
  String phase=a.optString("phase068");
  WavTrimFollow068.Mode wavMode=WavTrimFollow068.reply(text,a);
  if((phase.equals("done")||phase.equals("paused"))&&wavMode!=null){if(wavMode.kind.equals("hold"))return new Action(WavTrimFollow068.HOLD,a);Action out=new Action((Goal)null,text,Collections.emptyList(),new JSONObject(),false);out.keep=a;out.operation="follow_wav_trim";return out;}

  GoalRepairFollow068.Request follow=GoalRepairFollow068.request(text,a);
  if((phase.equals("done")||phase.equals("paused"))&&follow!=null){Action out=new Action((Goal)null,text,Collections.emptyList(),new JSONObject(),false);out.keep=a;out.operation="follow_repair";return out;}

  if(phase.equals("revision_confirm")&&GoalRevision068.DECLINE.contains(t)){JSONObject back=new JSONObject(a.toString());back.remove(GoalRevision068.CANDIDATE);back.put("phase068","paused");return new Action("Anulowałem poprawkę zakresu. Poprzedni plan bez zmian.",back);}
  if(phase.equals("paused")&&a.has(PortableRole069.KEY)&&GoalRevision068.looks(text))return new Action("Kod sposobu wiąże dokładne pliki. Odrzuć lokalny plan i podaj nowy kod z poprawnymi ścieżkami.",a);
  if(phase.equals("revision_confirm")&&GoalRevision068.ACCEPT.contains(t)||phase.equals("paused")&&GoalRevision068.looks(text)){Action task=new Action((Goal)null,TextWorkshop065.digest(text),Collections.emptyList(),new JSONObject(),false);task.operation=phase.equals("revision_confirm")?"confirm_revision":"propose_revision";task.keep=a;return task;}
  if((phase.equals("done")||phase.equals("paused"))&&GoalConclusion068.request(text)){Action out=new Action((Goal)null,"",Collections.emptyList(),new JSONObject(),false);out.keep=a;out.operation="explain_previous";return out;}
  String reportRequest=GoalReport068.request(text);
  if((phase.equals("done")||phase.equals("paused"))&&reportRequest!=null){if(reportRequest.equals("hold"))return new Action(GoalReport068.MIXED,a);Action out=new Action((Goal)null,"",Collections.emptyList(),new JSONObject(),false);out.keep=a;out.operation="goal_report";return out;}

  if(phase.equals("portable_confirm")&&GoalWorkflowShape068.DECLINE.contains(t))return new Action("Anulowałem kontrolę kodu sposobu. Niczego nie odczytałem.",null);
  if(phase.equals("portable_confirm")&&GoalWorkflowShape068.ACCEPT.contains(t)){Action r=restore(h,a,project,workflow);if(r==null||!"portable".equals(r.goal.reason)||r.fields.has(PortableRole069.KEY))return new Action(HOLD,null);r.fields.put(PortableRole069.KEY,TextWorkshop065.digest(text));return r;}
  if(phase.equals("reuse_confirm")&&GoalWorkflowShape068.DECLINE.contains(t))return new Action("Anulowałem proponowaną kontrolę. Niczego nie odczytałem.",null);
  if(phase.equals("reuse_confirm")&&GoalWorkflowShape068.ACCEPT.contains(t)){
   Action r=restore(h,a,project,workflow);if(r==null||!r.goal.mode.equals("reuse"))return new Action("Nie potwierdziłem aktualnego zapamiętanego sposobu. Niczego nie odczytałem.",null);
   JSONObject row=GoalWorkflowShape068.row(workflow,project,r.targets,r.goal.reason.isEmpty()?null:r.goal.reason);if(row==null||!GoalWorkflowShape068.fingerprint(row).equals(r.fields.optString("reuse_record068")))return new Action(HOLD,null);
   r.goal=GoalWorkflowShape068.goalFor(row,r.targets);if(r.goal==null)return new Action(HOLD,null);r.fields.put("reuse_confirm068",TextWorkshop065.digest(text));return r;
  }
  if(TaskStatus067.request(text)){
   if(restore(h,a,project,workflow)==null)return new Action(HOLD,null);String answer;
   switch(phase){case "family":answer="Czekam na wybór jednego rzeczywistego pliku z metadanych projektu. Niczego jeszcze nie odczytałem.";break;case "targets":answer="Czekam na nazwy plików do tego lokalnego celu. Żaden odczyt jeszcze się nie rozpoczął.";break;case "revision_confirm":answer="Czekam na Twój wybór, czy poprawić niepotwierdzony plik. Zachowany plan bez zmian.";break;case "portable_confirm":answer="Czekam na Twój wybór, czy wykonać kontrolę kodu sposobu. Żaden odczyt jeszcze się nie rozpoczął.";break;case "reuse_confirm":answer="Czekam na Twój wybór, czy wykonać zapamiętaną kontrolę. Żaden odczyt jeszcze się nie rozpoczął.";break;case "hash_expected":answer="Czekam na oczekiwaną sumę SHA-256. Niczego jeszcze nie odczytałem.";break;case "metric":answer="Czekam na doprecyzowanie rodzaju pomiaru. Żaden odczyt jeszcze się nie rozpoczął.";break;case "resolve":answer="Czekam na wskazanie pliku "+a.optString("need068")+". Żaden krok nie został jeszcze odczytany.";break;case "done":case "paused":
    int good=a.optInt("verified_count068",-1),total=a.optInt("step_count068",-1);if(good<0||good>total||total>MAX_STEPS)return new Action(HOLD,null);answer="Plan lokalny "+(phase.equals("done")?"zakończony":"wstrzymany")+": "+good+"/"+total+" kroków ma odczyt narzędzia; "+(total-good)+" niepotwierdzonych. Nie wykonuję pracy w tle.";break;default:return new Action(HOLD,null);}
   return new Action(answer,a);
  }
  List<String> rp=replyTargets(text);Integer choose=FileSelection067.request(text);if(choose==null&&t.matches("[1-9]|10"))choose=Integer.parseInt(t);
  boolean mr=phase.equals("metric")&&rp==null&&(choose!=null||t.matches("(?:wybieram |wybierz )?[1-3]")||replyMode(text)!=null||GoalMetricPreference068.correctionLike(text));
  boolean er=phase.equals("hash_expected")&&(exactExpected(text)!=null||t.matches("[a-f0-9]{1,128}")||t.startsWith("oczekiwana suma"));
  boolean retry=Arrays.asList("sprobuj jeszcze raz","sprobuj ponownie").contains(t);
  if(phase.equals("paused")&&retry){Action r=restore(h,saved,project,workflow);if(r==null)return new Action(RETRY,null);r.resume=true;return r;}
  if(!(phase.equals("targets")&&rp!=null||mr||er||phase.equals("family")&&choose!=null||phase.equals("resolve")&&(rp!=null||choose!=null)))return start(text,project);
  Action r=restore(h,a,project,workflow);if(r==null)return new Action(HOLD,null);
  if(phase.equals("family")){String family=SemanticFileScope068.infer(MeasurementFollow067.sourceText(h,r.source));List<String> options=familyOptions(r.fields);if(!SemanticFileScope068.validChoices(family,options)||choose==null||choose<1||choose>options.size())return new Action(HOLD,a);String path=options.get(choose-1);if(!SemanticFileScope068.supported(family).equals(ext(path)))return new Action("Dla tego formatu nie mam potwierdzonego lokalnego pomiaru. Wybierz inny wskazany plik; nie odczytałem treści.",a);r.targets=Arrays.asList(path);r.fields.put(AUTO_FIELD,new JSONArray(r.targets)).put(FAMILY_CHOICE,TextWorkshop065.digest(text));}
  else if(phase.equals("targets")){
   Set<String> types=new HashSet<>();for(String p:rp)types.add(ext(p));
   if(!r.goal.formats.isEmpty()&&!types.equals(new HashSet<>(r.goal.formats))){List<String> labels=new ArrayList<>();for(String s:r.goal.formats)labels.add(s.substring(1).toUpperCase(Locale.ROOT));return new Action("Potrzebuję nazw plików zgodnych z poprzednim celem: "+String.join(", ",labels)+". Nie odczytałem jeszcze plików.",a);}
   r.targets=rp;r.fields.put("target_source068",TextWorkshop065.digest(text));
  }else if(phase.equals("hash_expected")){if(!r.goal.mode.equals("hash_expected"))return new Action(HOLD,null);if(exactExpected(text)==null)return new Action("Potrzebuję dokładnej oczekiwanej sumy SHA-256: 64 znaki 0–9 lub a–f. Niczego jeszcze nie odczytałem.",a);r.goal=new Goal("hash",r.goal.targets,r.goal.formats,"");r.goal.expected=exactExpected(text);r.fields.put("metric_source068",TextWorkshop065.digest(text));}
  else if(phase.equals("metric")){String m=metricChoice(text,r.goal,r.targets);if(m==null)return new Action("Wybierz jeden z podanych wyników. Niczego jeszcze nie odczytałem.",a);r.goal=new Goal(m,r.goal.targets,r.goal.formats,"");r.fields.put("metric_source068",TextWorkshop065.digest(text));}
  else{
   String need=a.optString("need068"),path=null;JSONArray selected=new JSONArray();if(!r.targets.contains(need))return new Action(HOLD,null);
   if(rp!=null&&rp.size()==1)path=rp.get(0);
   else{JSONArray choices=a.optJSONArray("choices068");if(choices==null||choose==null||choose<1||choose>choices.length()||choices.length()>10)return new Action(HOLD,null);path=choices.optString(choose-1);selected=choices;}
   if(!ext(path).equals(ext(need)))return new Action(HOLD,null);
   JSONArray overrides=new JSONArray(),old=r.fields.optJSONArray("overrides068");if(old!=null)for(int i=0;i<old.length();i++){JSONObject p=old.getJSONObject(i);if(!need.equals(p.optString("target")))overrides.put(p);}
   overrides.put(new JSONObject().put("target",need).put("source",TextWorkshop065.digest(text)).put("path",path).put("choices",selected));r.fields.put("overrides068",overrides);
   // Exact prior displayed candidate list must be rechecked once on worker.
   if(selected.length()>0)r.operation="recheck:"+need;
  }
  return r;
 }
 static Map<String,String> overrides(JSONArray h,Action a)throws Exception{
  JSONArray arr=a.fields.optJSONArray("overrides068");Map<String,String> result=new LinkedHashMap<>();
  if(a.fields.has(GoalRevision068.KEY)){if(arr!=null&&arr.length()>0)return null;return GoalRevision068.override(h,a.fields.optJSONObject(GoalRevision068.KEY),a.targets);}
  if(arr==null)return result;if(arr.length()>MAX_TARGETS)return null;
  for(int i=0;i<arr.length();i++){JSONObject p=arr.getJSONObject(i);if(!GoalContract068.keys(p,"target","source","path","choices"))return null;
   String target=p.optString("target"),path=p.optString("path"),raw=MeasurementFollow067.sourceText(h,p.optString("source"));
   if(!a.targets.contains(target)||result.containsKey(target)||!lexical(path)||!ext(path).equals(ext(target))||raw==null)return null;
   List<String> rp=replyTargets(raw);if(rp!=null&&rp.size()==1&&path.equals(rp.get(0))){result.put(target,path);continue;}
   Integer n=FileSelection067.request(raw);if(n==null&&raw.trim().matches("[1-9]|10"))n=Integer.parseInt(raw.trim());JSONArray choices=p.optJSONArray("choices");
   if(n==null||choices==null||n<1||n>choices.length()||choices.length()>10||!path.equals(choices.optString(n-1)))return null;
   if(!path.substring(path.lastIndexOf('/')+1).equalsIgnoreCase(target.substring(target.lastIndexOf('/')+1)))return null;result.put(target,path);
  }return result;
 }
 static TextWorkshop065.Result answer(Host host,Action a,String phase,String msg)throws Exception{return new TextWorkshop065.Result(msg,anchor(host.project,a.source,phase,a.fields));}
 static TextWorkshop065.Result learnShape(JSONArray history,Action a,Host host)throws Exception{
  String bad="Nie zapamiętałem sposobu: nie potwierdziłem kompletnego poprzedniego planu i jego wyników.";
  if(a.keep==null||!"done".equals(a.keep.optString("phase068"))||!host.project.equals(a.keep.optString("project"))||!a.keep.optBoolean("goal_flow068")||!host.scope.valid()||host.workflow==null)return new TextWorkshop065.Result("Nie zapamiętałem sposobu: najpierw zakończ pełną lokalną kontrolę kilku plików.",null);
  JSONObject sc=storedScope(host.scopeStore);if(sc==null||!a.keep.optString("plan_sha068").equals(sc.optString("plan_sha068"))||!a.keep.optString("source068").equals(sc.optString("source068"))||sc.has("reuse_record068")||sc.has(AUTO_FIELD)||sc.has("overrides068")||sc.has(GoalRevision068.KEY))return new TextWorkshop065.Result(bad,null);
  Action old=restore(history,sc,host.project,host.workflow);if(old==null||!GoalWorkflowShape068.MODES.contains(old.goal.mode)||old.goal.targets.size()<2||!old.goal.targets.equals(old.targets))return new TextWorkshop065.Result(bad,null);
  List<Step> steps=skeleton(old.goal,old.targets);if(steps==null)return new TextWorkshop065.Result(bad,null);
  JSONArray descriptors=new JSONArray();int i=0;for(Step step:steps){Resolution r=host.resolver.locate(step.path);if(!step.path.equals(r.path))return new TextWorkshop065.Result(bad,null);descriptors.put(new JSONObject().put("id","s"+(++i)).put("tool",step.kind).put("args",new JSONObject().put("path",step.path).put("requested",step.requested)).put("effect","local_read"));}
  JSONObject plan=GoalContract068.build(sc.optString("source068"),host.project,descriptors,"none",MAX_STEPS),row=GoalRunner068.load(host.checkpoint);
  if(row==null||!"done".equals(row.optString("phase"))||!plan.optString("plan_sha").equals(row.optString("plan_sha"))||!sc.optString("plan_sha068").equals(row.optString("plan_sha"))||!sc.optString("source068").equals(row.optString("goal_sha"))||!host.project.equals(row.optString("project")))return new TextWorkshop065.Result(bad,null);
  JSONArray reports=row.getJSONArray("reports");if(reports.length()!=steps.size())return new TextWorkshop065.Result(bad,null);
  for(i=0;i<reports.length();i++){JSONObject d=descriptors.getJSONObject(i),r=reports.getJSONObject(i).getJSONObject("result"),e=r.getJSONObject("evidence");String report=r.getString("message");
   if(!GoalContract068.validResult(d,r)||!reportVerified(d.optString("tool"),d.getJSONObject("args").optString("path"),report)||!verifiedExpected(d,report)||e.length()!=3||!GoalContract068.digest(report).equals(e.optString("report_sha"))||!GoalContract068.digest(d).equals(e.optString("step_sha"))||!"bounded_tool_report".equals(e.optString("scope"))||PersonalMemory.sensitive(report)||!ProjectReadPolicy.scrub(report).equals(report))return new TextWorkshop065.Result(bad,null);}
  if(!host.scope.valid())return new TextWorkshop065.Result(bad,null);
  if("replace_named".equals(a.operation)){
   String name=a.fields.optString("name069"),before=host.workflow.load(),raw=GoalWorkflowShape068.replaceNamed(before,host.project,old.targets,old.goal.mode,steps,System.currentTimeMillis(),name);
   if(raw==null)return new TextWorkshop065.Result("Nie zastąpiłem sposobu: wymagana jest istniejąca nazwa i ta sama kolejność typów plików.",a.keep);
   if(!host.scope.valid()||!Objects.equals(before,host.workflow.load()))return new TextWorkshop065.Result(bad,null);
   if(raw.equals(before))return new TextWorkshop065.Result("Nazwany sposób już ma te same sprawdzone kroki.",a.keep);
   host.workflow.save(raw);return new TextWorkshop065.Result("Zastąpiłem nazwany sposób „"+name+"” nowymi sprawdzonymi krokami. Pozostałe sposoby bez zmian. Nie zapisuję nazw plików ani wyników.",null);
  }
  if(a.fields.has("name069"))for(JSONObject rec:GoalWorkflowShape068.records(host.workflow.load(),System.currentTimeMillis()))if(host.project.equals(rec.optString("project"))&&a.fields.optString("name069").equals(rec.optString("name")))return new TextWorkshop065.Result("Ta nazwa jest już zajęta. Wybierz inną; poprzedni sposób pozostał bez zmian.",a.keep);
  JSONObject prior=GoalWorkflowShape068.row(host.workflow,host.project,old.targets);String raw=GoalWorkflowShape068.remember(host.workflow.load(),host.project,old.targets,old.goal.mode,steps,System.currentTimeMillis(),a.fields.has("name069")?a.fields.optString("name069"):null);if(raw==null)return new TextWorkshop065.Result(bad,null);host.workflow.save(raw);
  if(a.fields.has("name069")){String name=a.fields.optString("name069");return new TextWorkshop065.Result("Zapamiętałem nazwany sposób „"+name+"”. Podaj nowe pliki: „Sprawdź sposobem "+name+": …”. Nie zapisuję nazw plików ani wyników.",null);}
  List<String> labels=new ArrayList<>();for(String tp:GoalWorkflowShape068.types(old.targets))labels.add(tp.substring(1).toUpperCase(Locale.ROOT));
  return new TextWorkshop065.Result("Zapamiętałem sprawdzony sposób dla tej kolejności typów plików: "+String.join(", ",labels)+". Nie zapisuję nazw ani wyników. Gdy podasz nowe pliki i napiszesz „Sprawdź tak samo”, zaproponuję tę kontrolę; możesz napisać „Zapomnij sposób sprawdzania”."+(prior!=null&&(!old.goal.mode.equals(prior.optString("mode"))||!GoalWorkflowShape068.matches(prior,steps,old.targets))?" Zastąpiłem wcześniejszy sposób dla tej samej kolejności typów.":""),null);
 }
 static class Evidence{List<Step> steps;List<String> reports;Evidence(List<Step> s,List<String> r){steps=s;reports=r;}}
 static Evidence savedEvidence(JSONArray history,Action a,Host host){
  try{
   JSONObject sc=storedScope(host.scopeStore),prior=a.keep;if(sc==null||prior==null||!host.scope.valid()||!host.project.equals(prior.optString("project")))throw new IllegalArgumentException("scope");
   for(Iterator<String> it=sc.keys();it.hasNext();){String k=it.next();if(!prior.has(k)||!GoalContract068.canonical(sc.get(k)).equals(GoalContract068.canonical(prior.get(k))))throw new IllegalArgumentException("scope");}
   Action old=restore(history,sc,host.project,host.workflow);if(old==null)throw new IllegalArgumentException("scope");List<Step> steps=skeleton(old.goal,old.targets);Map<String,String> override=overrides(history,old);if(steps==null||override==null)throw new IllegalArgumentException("scope");
   JSONArray descriptors=new JSONArray();int i=0;for(Step step:steps){step.path=override.getOrDefault(step.requested,step.requested);JSONObject args=new JSONObject().put("path",step.path).put("requested",step.requested);if(step.expected!=null)args.put("expected",step.expected);descriptors.put(new JSONObject().put("id","s"+(++i)).put("tool",step.kind).put("args",args).put("effect","local_read"));}
   JSONObject plan=GoalContract068.build(sc.optString("source068"),host.project,descriptors,"none",MAX_STEPS),row=GoalRunner068.load(host.checkpoint);
   if(row==null||!plan.optString("plan_sha").equals(row.optString("plan_sha"))||!sc.optString("plan_sha068").equals(row.optString("plan_sha"))||!sc.optString("source068").equals(row.optString("goal_sha"))||!host.project.equals(row.optString("project"))||row.getInt("next")!=prior.optInt("verified_count068",-1)||steps.size()!=prior.optInt("step_count068",-1)||"done".equals(row.optString("phase"))!="done".equals(prior.optString("phase068")))throw new IllegalArgumentException("checkpoint");
   JSONArray reports=row.getJSONArray("reports"),ids=row.getJSONArray("ids");if(ids.length()!=steps.size())throw new IllegalArgumentException("ids");for(i=0;i<ids.length();i++)if(!ids.getString(i).equals(descriptors.getJSONObject(i).getString("id")))throw new IllegalArgumentException("ids");
   List<String> messages=new ArrayList<>();for(i=0;i<reports.length();i++){JSONObject d=descriptors.getJSONObject(i),r=reports.getJSONObject(i).getJSONObject("result"),e=r.getJSONObject("evidence");String report=r.getString("message");
    if(!GoalContract068.validResult(d,r)||!reportVerified(d.optString("tool"),d.getJSONObject("args").optString("path"),report)||!verifiedExpected(d,report)||e.length()!=3||!GoalContract068.digest(report).equals(e.optString("report_sha"))||!GoalContract068.digest(d).equals(e.optString("step_sha"))||!"bounded_tool_report".equals(e.optString("scope"))||PersonalMemory.sensitive(report)||!ProjectReadPolicy.scrub(report).equals(report))throw new IllegalArgumentException("evidence");messages.add(report);}
   if(!host.scope.valid())throw new IllegalArgumentException("scope");return new Evidence(steps,messages);
  }catch(Exception e){return null;}
 }
 static TextWorkshop065.Result explainPrevious(JSONArray history,Action a,Host host){Evidence e=savedEvidence(history,a,host);return e==null?new TextWorkshop065.Result(GoalConclusion068.HOLD,null):new TextWorkshop065.Result(GoalConclusion068.render(e.steps,e.reports),a.keep);}
 static TextWorkshop065.Result followRepair(JSONArray history,Action a,Host host)throws Exception{Evidence e=savedEvidence(history,a,host);GoalRepairFollow068.Request req=GoalRepairFollow068.request(a.source,a.keep);return e==null||req==null?new TextWorkshop065.Result(GoalRepairFollow068.HOLD,null):GoalRepairFollow068.handle(a.keep,req,e.steps,e.reports,host);}
 static TextWorkshop065.Result run(JSONArray history,Action a,Host host)throws Exception{
  if("recheck_goal".equals(a.operation)){
   if(a.keep==null||!"done".equals(a.keep.optString("phase068")))return new TextWorkshop065.Result(GoalRecheck069.HOLD,null);
   try{Action previous=restore(history,storedScope(host.scopeStore),host.project,host.workflow);if(previous==null)return new TextWorkshop065.Result(GoalRecheck069.HOLD,null);previous.operation="refresh_exec";previous.keep=a.keep;return run(history,previous,host);}catch(Exception e){return new TextWorkshop065.Result(GoalRecheck069.HOLD,a.keep);}
  }
  final boolean refresh="refresh_exec".equals(a.operation);
  final Evidence oldRefresh=refresh?savedEvidence(history,a,host):null;
  final String oldRefreshRaw=refresh?host.checkpoint.load():null,oldRefreshScope=refresh?host.scopeStore.load():null;
  if(refresh){
   if(oldRefresh==null||oldRefresh.steps.isEmpty()||oldRefresh.steps.size()!=oldRefresh.reports.size())return new TextWorkshop065.Result(GoalRecheck069.HOLD,null);
   for(Step step:oldRefresh.steps)if(!step.path.equals(host.resolver.locate(step.path).path))return new TextWorkshop065.Result(GoalRecheck069.HOLD,a.keep);
   if(!host.scope.valid()||!Objects.equals(oldRefreshRaw,host.checkpoint.load())||!Objects.equals(oldRefreshScope,host.scopeStore.load()))return new TextWorkshop065.Result(GoalRecheck069.HOLD,null);
  }

  if("follow_wav_trim".equals(a.operation)){Evidence e=savedEvidence(history,a,host);WavTrimFollow068.Mode mode=WavTrimFollow068.reply(a.source,a.keep);return e==null||mode==null||host.wavHost==null?new TextWorkshop065.Result(WavTrimFollow068.HOLD,null):WavTrimFollow068.handleGoal(history,host.wavHost,a.source,a.keep,mode,e.steps,e.reports);}

  if("propose_revision".equals(a.operation))return GoalRevision068.propose(history,a,host);
  if("confirm_revision".equals(a.operation))return GoalRevision068.confirm(history,a,host);
  if("goal_selective_recheck".equals(a.operation))return GoalSelectiveRecheck069.run(history,a,host);
  if("selective_conclusion".equals(a.operation)){Evidence e=GoalSelectiveRecheck069.evidence(history,a.keep,host);return new TextWorkshop065.Result(e==null?GoalSelectiveRecheck069.HOLD:"Wnioski z ostatniej wybranej kontroli:\n"+GoalConclusion068.render(e.steps,e.reports).replace("Możesz wznowić plan.","Możesz ponownie zlecić wybrane pomiary."),e==null?null:a.keep);}
  if("goal_acceptance".equals(a.operation)){Evidence e=a.keep!=null&&GoalSelectiveRecheck069.KEY.equals(a.keep.optString("kind"))?GoalSelectiveRecheck069.evidence(history,a.keep,host):savedEvidence(history,a,host);List<GoalAcceptance069.Criterion> criteria=GoalAcceptance069.parse(a.source);return new TextWorkshop065.Result(e==null||criteria==null?GoalAcceptance069.HOLD:GoalAcceptance069.render(criteria,e.steps,e.reports),e==null?null:a.keep);}
  if("explain_previous".equals(a.operation))return explainPrevious(history,a,host);
  if("follow_repair".equals(a.operation))return followRepair(history,a,host);
  if("goal_report".equals(a.operation))return GoalReport068.handle(a.keep,host.project,savedEvidence(history,a,host));
  if("forget_preference".equals(a.operation)){if(!host.scope.valid()||host.preference==null)return new TextWorkshop065.Result("Nie potwierdziłem usunięcia wyboru pomiaru.",null);host.preference.save(GoalMetricPreference068.forget(host.preference.load(),host.project,System.currentTimeMillis()));return new TextWorkshop065.Result("Zapomniałem wybory pomiaru dla tego projektu. Nie zmieniłem żadnego pliku.",null);}
  if("list_named".equals(a.operation)||"forget_named".equals(a.operation)){if(!host.scope.valid()||host.workflow==null)return new TextWorkshop065.Result(HOLD,null);String raw=host.workflow.load();if("list_named".equals(a.operation))return new TextWorkshop065.Result(GoalWorkflowShape068.listing(raw,host.project,System.currentTimeMillis()),null);String name=a.fields.optString("name069");boolean found=false;for(JSONObject rec:GoalWorkflowShape068.records(raw,System.currentTimeMillis()))if(host.project.equals(rec.optString("project"))&&name.equals(rec.optString("name")))found=true;if(!found)return new TextWorkshop065.Result("Nie mam takiego nazwanego sposobu w tym projekcie.",null);host.workflow.save(GoalWorkflowShape068.forgetNamed(raw,host.project,name,System.currentTimeMillis()));return new TextWorkshop065.Result("Usunąłem nazwany sposób „"+name+"” z pamięci tego projektu.",null);}
  if("export_portable_role".equals(a.operation)){if(!host.scope.valid()||host.workflow==null)return new TextWorkshop065.Result(HOLD,null);return new TextWorkshop065.Result(PortableRole069.export(host.workflow.load(),host.project,a.fields.optString("name069"),System.currentTimeMillis()),null);}
  if("learn_shape".equals(a.operation)||"replace_named".equals(a.operation))return learnShape(history,a,host);
  if("forget_shape".equals(a.operation)){if(!host.scope.valid()||host.workflow==null)return new TextWorkshop065.Result("Nie potwierdziłem usunięcia sposobu sprawdzania.",null);host.workflow.save(GoalWorkflowShape068.forget(host.workflow.load(),host.project,System.currentTimeMillis()));return new TextWorkshop065.Result("Zapomniałem zapamiętane sposoby sprawdzania w tym projekcie. Nie zmieniłem żadnego pliku.",null);}
  if("discard".equals(a.operation)){host.checkpoint.clear();host.scopeStore.clear();return new TextWorkshop065.Result("Odrzuciłem tylko lokalny zapis planu. Nie zmieniłem żadnego pliku projektu.",null);}
  if("status_checkpoint".equals(a.operation)){
   if(!host.scope.valid())return new TextWorkshop065.Result(RETRY,null);JSONObject saved=storedScope(host.scopeStore),row=GoalRunner068.load(host.checkpoint);
   if(saved==null||a.keep==null||!GoalContract068.canonical(saved).equals(GoalContract068.canonical(a.keep))||row==null||!host.project.equals(row.optString("project"))||!saved.optString("source068").equals(row.optString("goal_sha"))||!saved.optString("plan_sha068").equals(row.optString("plan_sha")))return new TextWorkshop065.Result(RETRY,null);
   int good=row.getInt("next"),total=row.getJSONArray("ids").length();boolean done="done".equals(row.optString("phase"));JSONObject e=new JSONObject(saved.toString()).put("phase068",done?"done":"paused").put("verified_count068",good).put("step_count068",total);
   return new TextWorkshop065.Result("Odczytałem zapis postępu po przerwaniu poprzedniej sesji: "+good+"/"+total+" kroków ma potwierdzony wynik. Nie wykonuję pracy w tle. Napisz „Wznów plan”, aby "+(done?"odzyskać zapisany raport":"kontynuować tylko pozostałe kroki")+".",e);
  }
  if(a.direct!=null)return new TextWorkshop065.Result(a.direct,a.keep);
  if(!host.scope.valid())return new TextWorkshop065.Result(HOLD,null);
  if("portable".equals(a.goal.reason)){
   if(!a.fields.has(PortableRole069.KEY)){List<Step> spec=skeleton(a.goal,a.targets);if(spec==null)return new TextWorkshop065.Result(HOLD,null);List<String> labels=new ArrayList<>();int n=0;for(Step step:spec)labels.add((++n)+". "+step.path+" — "+ArtifactIntent065.label(step.kind));return answer(host,a,"portable_confirm","Kod sposobu nie jest dowodem wcześniejszego wykonania. Sprawdzę lokalnie: "+String.join("; ",labels)+". Wykonać tę kontrolę? Niczego jeszcze nie odczytałem.");}
   if(!a.targets.equals(a.goal.targets)||!PortableRole069.same(a.goal,PortableRole069.parse(MeasurementFollow067.sourceText(history,a.source)))||!GoalWorkflowShape068.ACCEPT.contains(GoalWorkflowShape068.norm(MeasurementFollow067.sourceText(history,a.fields.optString(PortableRole069.KEY)))))return new TextWorkshop065.Result(HOLD,null);
  }
  if(a.goal.mode.equals("reuse")){
   JSONObject row=GoalWorkflowShape068.row(host.workflow,host.project,a.targets,a.goal.reason.isEmpty()?null:a.goal.reason);Goal learned=GoalWorkflowShape068.goalFor(row,a.targets);List<Step> spec=learned==null?null:skeleton(learned,a.targets);
   if(!GoalWorkflowShape068.matches(row,spec,a.targets))return new TextWorkshop065.Result("Nie mam sprawdzonego sposobu dla tej kolejności typów plików w tym projekcie. Niczego jeszcze nie odczytałem.",null);
   a.fields.put("reuse_record068",GoalWorkflowShape068.fingerprint(row));if(!a.goal.reason.isEmpty())a.fields.put("reuse_name069",a.goal.reason);List<String> labels=new ArrayList<>();int n=0;for(Step step:spec)labels.add((++n)+". "+step.path+" — "+ArtifactIntent065.label(step.kind));
   return answer(host,a,"reuse_confirm","Proponuję sprawdzony wcześniej sposób"+(a.goal.reason.isEmpty()?"":" „"+a.goal.reason+"”")+" dla nowych plików: "+String.join("; ",labels)+". Wykonać tę samą kontrolę? Niczego jeszcze nie odczytałem.");
  }
  if(a.fields.has("reuse_record068")){JSONObject row=GoalWorkflowShape068.row(host.workflow,host.project,a.targets,a.fields.has("reuse_name069")?a.fields.optString("reuse_name069"):null);if(row==null||!GoalWorkflowShape068.fingerprint(row).equals(a.fields.optString("reuse_record068"))||!a.goal.mode.equals(row.optString("mode"))||!GoalWorkflowShape068.matches(row,skeleton(a.goal,a.targets),a.targets)||!GoalWorkflowShape068.ACCEPT.contains(GoalWorkflowShape068.norm(MeasurementFollow067.sourceText(history,a.fields.optString("reuse_confirm068")))))return new TextWorkshop065.Result("Nie potwierdziłem aktualnego zapamiętanego sposobu. Niczego nie odczytałem.",null);}
  if(a.goal.mode.equals("hash_expected"))return answer(host,a,"hash_expected","Do porównania SHA-256 pliku "+a.targets.get(0)+" potrzebuję oczekiwanej sumy (64 znaki szesnastkowe). Podaj ją; niczego jeszcze nie odczytałem.");
  if(a.goal.mode.equals("clarify")){List<String[]> rows=metricOptions(a.goal,a.targets);if(rows.size()<2)return new TextWorkshop065.Result("Nie mam potwierdzonego pomiaru tego celu w całym zakresie. Jaki konkretny lokalny parametr plików mam sprawdzić? Niczego jeszcze nie odczytałem.",null);List<String> labels=new ArrayList<>();for(int j=0;j<rows.size();j++)labels.add((j+1)+". "+rows.get(j)[1]);return answer(host,a,"metric","Który wynik chcesz otrzymać? "+String.join("; ",labels)+". Niczego jeszcze nie odczytałem."+(a.goal.reason.equals("size")?GoalMetricPreference068.advice(host,a.goal,rows):""));}
  String family=SemanticFileScope068.infer(MeasurementFollow067.sourceText(history,a.source));
  if(!refresh&&a.fields.has(AUTO_FIELD)){List<String> current;if(a.fields.has(FAMILY_OPTIONS)){List<String> expected=familyOptions(a.fields);current=family==null||host.familyInventory==null?null:host.familyInventory.unique(SemanticFileScope068.extensions(family));if(host.cancel.requested())return new TextWorkshop065.Result("Przerwałem ponowne sprawdzenie zakresu. Zapis poprzedniego planu bez zmian.",null);if(!Objects.equals(expected,current))return new TextWorkshop065.Result(a.resume?RETRY:"Lista plików zmieniła się od pytania. Nie zgaduję wyboru; ponów cel. Niczego jeszcze nie odczytałem.",null);current=a.targets;}else current=host.inventory==null?null:host.inventory.unique(a.goal.formats);if(host.cancel.requested())return new TextWorkshop065.Result("Przerwałem ponowne sprawdzenie zakresu. Zapis poprzedniego planu bez zmian.",null);if(!a.targets.equals(current))return new TextWorkshop065.Result(RETRY,null);}
  if(a.targets.isEmpty()&&autoScope(MeasurementFollow067.sourceText(history,a.source),a.goal)){List<String> exact;if(family!=null){List<String> options=host.familyInventory==null?null:host.familyInventory.unique(SemanticFileScope068.extensions(family));if(host.cancel.requested())return answer(host,a,"targets","Przerwałem przegląd metadanych folderu. Niczego jeszcze nie odczytałem.");if(options==null)return answer(host,a,"targets","Nie potwierdziłem kompletnej, bezpiecznej listy plików w tym zakresie. Podaj dokładną nazwę lub zawęź folder; niczego jeszcze nie odczytałem.");if(options.isEmpty())return answer(host,a,"targets","Nie znalazłem dostępnych plików tego rodzaju w wybranym zakresie. Nie odczytałem żadnego pliku.");if(!SemanticFileScope068.validChoices(family,options))return new TextWorkshop065.Result(HOLD,null);boolean any=false;for(String path:options)if(SemanticFileScope068.supported(family).equals(ext(path)))any=true;if(!any)return answer(host,a,"targets","Znalazłem pliki tego rodzaju, ale żaden format nie ma potwierdzonego lokalnego pomiaru. Nie odczytałem treści.");if(options.size()>1){List<String> labels=new ArrayList<>();for(int i=0;i<options.size();i++)labels.add((i+1)+". "+options.get(i)+" — "+SemanticFileScope068.label(family,options.get(i)));a.fields.put(FAMILY_OPTIONS,new JSONArray(options));return answer(host,a,"family","Znalazłem kilka plików pasujących do opisu. Który sprawdzić? "+String.join("; ",labels)+". Niczego jeszcze nie odczytałem.");}exact=options;a.fields.put(FAMILY_OPTIONS,new JSONArray(options));}else exact=host.inventory==null?null:host.inventory.unique(a.goal.formats);if(host.cancel.requested())return answer(host,a,"targets","Przerwałem przegląd metadanych folderu. Niczego jeszcze nie odczytałem.");if(autoTargetsValid(exact,a.goal)){if(skeleton(a.goal,exact)==null)return new TextWorkshop065.Result("Znalazłem pliki, ale nie potwierdziłem pomiaru wszystkich typów w limicie sześciu kroków. Wskaż mniejszy zakres lub inny pomiar; niczego jeszcze nie odczytałem.",null);a.targets=exact;a.fields.put(AUTO_FIELD,new JSONArray(exact));}else return answer(host,a,"targets","Nie znalazłem jednoznacznego, bezpiecznego zestawu po jednym pliku każdego wskazanego typu w wybranym projekcie. Podaj dokładne nazwy plików; niczego jeszcze nie odczytałem.");}
  if(a.targets.isEmpty()){
   List<String> types=new ArrayList<>();for(String s:a.goal.formats)types.add(s.substring(1).toUpperCase(Locale.ROOT));return answer(host,a,"targets","Rozumiem cel: "+MODES.get(a.goal.mode)+(types.isEmpty()?"":". Typy: "+String.join(", ",types))+". Podaj nazwy plików z bieżącego projektu (maks. sześć), np. „Dane.csv i Config.json”. Nie musisz formułować każdego polecenia osobno; po podaniu nazw sprawdzę je lokalnie.");
  }
  List<Step> steps=skeleton(a.goal,a.targets);if(steps==null)return new TextWorkshop065.Result("Nie potwierdziłem zgodności wybranego pomiaru ze wszystkimi plikami. Podaj nowy, mniejszy zakres lub inny konkretny parametr. Nie odczytałem żadnego pliku.",null);
  Map<String,String> overrides=overrides(history,a);if(overrides==null)return new TextWorkshop065.Result(HOLD,null);
  if(a.operation!=null&&a.operation.startsWith("recheck:")){
   String target=a.operation.substring(8);Resolution r=host.resolver.locate(target);JSONArray pairs=a.fields.getJSONArray("overrides068");JSONArray expected=null;
   for(int i=0;i<pairs.length();i++){JSONObject p=pairs.getJSONObject(i);if(target.equals(p.optString("target")))expected=p.optJSONArray("choices");}
   if(expected==null||r.choices==null||!GoalContract068.canonical(expected).equals(GoalContract068.canonical(new JSONArray(r.choices))))return new TextWorkshop065.Result(HOLD,null);
  }
  Map<String,String> resolved=new LinkedHashMap<>();
  for(String target:a.targets){
   if(resolved.containsKey(target))continue;
   String p=overrides.containsKey(target)?overrides.get(target):target;
   if(a.fields.has(GoalRevision068.KEY)){if(!lexical(p)||!ext(p).equals(ext(target)))return new TextWorkshop065.Result(HOLD,null);resolved.put(target,p);continue;}
   Resolution r=host.resolver.locate(p);
   if("portable".equals(a.goal.reason)&&(!p.equals(target)||!target.equals(r.path)))return new TextWorkshop065.Result("Nie potwierdziłem wszystkich dokładnie wskazanych nowych plików. Powtórz kod z poprawnymi ścieżkami. Niczego jeszcze nie odczytałem.",null);
   if(a.fields.has(AUTO_FIELD)&&(!p.equals(target)||!target.equals(r.path)))return new TextWorkshop065.Result(RETRY,null);
   if(r.path==null){
    if(a.resume)return new TextWorkshop065.Result(RETRY,null);
    JSONObject e=anchor(host.project,a.source,"resolve",a.fields).put("need068",target).put("choices068",new JSONArray(r.choices==null?Collections.emptyList():r.choices));
    String msg="Nie znalazłem dostępnego pliku "+target+". Podaj właściwą ścieżkę tego pliku w projekcie. Pozostałe kroki planu czekają.";
    if(r.choices!=null&&!r.choices.isEmpty()){List<String> items=new ArrayList<>();int n=0;for(String choice:r.choices)items.add((++n)+". "+choice);msg="Nie zgaduję pliku "+target+". Wybierz właściwy numer: "+String.join("; ",items)+". Pozostałe kroki planu czekają.";}
    return new TextWorkshop065.Result(msg,e);
   }
   if(!lexical(r.path)||!ext(r.path).equals(ext(target)))return new TextWorkshop065.Result(HOLD,null);resolved.put(target,r.path);
  }
  if(a.fields.has("reuse_record068")){JSONObject row=GoalWorkflowShape068.row(host.workflow,host.project,a.targets,a.fields.has("reuse_name069")?a.fields.optString("reuse_name069"):null);if(row==null||GoalWorkflowShape068.goalFor(row,a.targets)==null||!GoalWorkflowShape068.fingerprint(row).equals(a.fields.optString("reuse_record068"))||!GoalWorkflowShape068.matches(row,steps,a.targets))return new TextWorkshop065.Result("Nie potwierdziłem aktualnego zapamiętanego sposobu. Niczego jeszcze nie odczytałem.",null);}
  if("portable".equals(a.goal.reason)&&(!PortableRole069.same(a.goal,PortableRole069.parse(MeasurementFollow067.sourceText(history,a.source)))||!GoalWorkflowShape068.ACCEPT.contains(GoalWorkflowShape068.norm(MeasurementFollow067.sourceText(history,a.fields.optString(PortableRole069.KEY))))))return new TextWorkshop065.Result(HOLD,null);
  JSONArray descriptors=new JSONArray();int i=0;for(Step step:steps){step.path=resolved.get(step.requested);JSONObject args=new JSONObject().put("path",step.path).put("requested",step.requested);if(step.expected!=null)args.put("expected",step.expected);descriptors.put(new JSONObject().put("id","s"+(++i)).put("tool",step.kind).put("args",args).put("effect","local_read"));}
  JSONObject plan=GoalContract068.build(a.source,host.project,descriptors,"none",MAX_STEPS);
  JSONObject previous=GoalRunner068.load(host.checkpoint),scope;
  if(refresh){scope=storedScope(host.scopeStore);if(previous==null||scope==null||!"done".equals(previous.optString("phase"))||!plan.optString("plan_sha").equals(scope.optString("plan_sha068"))||!Objects.equals(oldRefreshRaw,host.checkpoint.load())||!Objects.equals(oldRefreshScope,host.scopeStore.load()))return new TextWorkshop065.Result(GoalRecheck069.HOLD,null);}
  else if(a.resume){scope=storedScope(host.scopeStore);if(previous==null||scope==null||!plan.optString("plan_sha").equals(scope.optString("plan_sha068")))return new TextWorkshop065.Result(RETRY,null);}
  else{
   if(previous!=null&&!"done".equals(previous.optString("phase")))return new TextWorkshop065.Result(BUSY,null);
   scope=anchor(host.project,a.source,"ready",a.fields).put("plan_sha068",plan.optString("plan_sha"));scope.remove("phase068");String raw=GoalContract068.canonical(scope);if(raw.length()>16000)throw new IOException();host.scopeStore.save(raw);
  }
  boolean completedReplay=a.resume&&previous!=null&&"done".equals(previous.optString("phase"));
  Map<String,JSONObject> observed=new HashMap<>();
  GoalRunner068.Verify savedCheck=(step,result)->host.scope.valid()&&reportVerified(step.getString("tool"),step.getJSONObject("args").getString("path"),result.getString("message"))&&verifiedExpected(step,result.getString("message"))&&result.getJSONObject("evidence").length()==3&&GoalContract068.digest(result.getString("message")).equals(result.getJSONObject("evidence").optString("report_sha"))&&GoalContract068.digest(step).equals(result.getJSONObject("evidence").optString("step_sha"))&&"bounded_tool_report".equals(result.getJSONObject("evidence").optString("scope"))&&!PersonalMemory.sensitive(result.getString("message"))&&ProjectReadPolicy.scrub(result.getString("message")).equals(result.getString("message"));
  GoalRunner068.Store activeStore=refresh?new GoalRecheck069.Temporary():host.checkpoint;
  JSONObject state=GoalRunner068.run(plan,activeStore,step->{
   int index=Integer.parseInt(step.getString("id").substring(1))-1;if(index<0||index>=steps.size()||!GoalContract068.canonical(step).equals(GoalContract068.canonical(descriptors.getJSONObject(index)))||!host.scope.valid())throw new IOException();
   if(refresh&&(!Objects.equals(oldRefreshRaw,host.checkpoint.load())||!Objects.equals(oldRefreshScope,host.scopeStore.load())))throw new IOException("Refresh scope changed");
   Step s=steps.get(index);Resolution actual=host.resolver.locate(s.path);if(!s.path.equals(actual.path))throw new IOException();
   String report=NaturalReadPlan066.report(new NaturalReadPlan066.Step(new ArrayList<>(Arrays.asList(new NaturalReadPlan066.Read(s.kind,s.kind.equals("hash")?new String[]{s.path,s.expected}:new String[]{s.path}))),null),host.reader);
   String status="verified";if(report==null||report.isEmpty()||report.length()>1000||report.contains(ReadonlyBatch065.FAIL)){status="failed";report=ReadonlyBatch065.FAIL;}else if(!reportVerified(s.kind,s.path,report))status="inconclusive";
   if(PersonalMemory.sensitive(report)||!ProjectReadPolicy.scrub(report).equals(report)){status="inconclusive";report="Nie potwierdziłem bezpiecznego ograniczonego raportu.";}
   JSONObject result=GoalContract068.stepResult(step,status,new JSONObject().put("report_sha",GoalContract068.digest(report)).put("step_sha",GoalContract068.digest(step)).put("scope","bounded_tool_report"),report);observed.put(step.optString("id"),result);return result;
  },(step,result)->observed.containsKey(step.optString("id"))&&GoalContract068.canonical(observed.get(step.optString("id"))).equals(GoalContract068.canonical(result))&&savedCheck.check(step,result),GoalContract068::validPlan,GoalContract068::validResult,savedCheck,a.resume,host.cancel,host.progress,GoalRunner068.MAX_MILLIS,android.os.SystemClock::elapsedRealtime);
  if(refresh){
   if(!"done".equals(state.optString("phase"))||state.getInt("next")!=steps.size()||host.cancel.requested())return new TextWorkshop065.Result(GoalRecheck069.HOLD,Objects.equals(oldRefreshRaw,host.checkpoint.load())&&Objects.equals(oldRefreshScope,host.scopeStore.load())?a.keep:null);
   Evidence revalidated=savedEvidence(history,a,host);
   if(revalidated==null||!revalidated.reports.equals(oldRefresh.reports)||!host.scope.valid()||!Objects.equals(oldRefreshRaw,host.checkpoint.load())||!Objects.equals(oldRefreshScope,host.scopeStore.load()))return new TextWorkshop065.Result(GoalRecheck069.HOLD,null);
   String answer=GoalRecheck069.comparison(steps,oldRefresh.reports,state.getJSONArray("reports"));host.checkpoint.save(activeStore.load());
   return new TextWorkshop065.Result(answer,a.keep);
  }
  int good=state.getInt("next"),total=steps.size();String summary=(completedReplay?"Odzyskałem zapisane wyniki lokalnego planu":a.resume?"Wznowiłem tylko niepotwierdzony i pozostałe kroki":"Wykonałem lokalny plan")+": "+good+"/"+total+" ma odczyt narzędzia; "+(total-good)+" niepotwierdzonych.";
  if(a.fields.has(FAMILY_OPTIONS))summary+=" Zakres ustaliłem na podstawie rzeczywistych metadanych wybranego projektu"+(a.fields.has(FAMILY_CHOICE)?" i wybranej przez Ciebie opcji.":".");else if(a.fields.has(AUTO_FIELD))summary+=" Wybrałem po jednym pliku każdego wskazanego typu na podstawie metadanych wybranego projektu.";
  JSONArray reports=state.getJSONArray("reports");StringBuilder out=new StringBuilder(summary);
  for(i=0;i<reports.length();i++){Step s=steps.get(i);out.append("\n").append(i+1).append(". ").append(s.path).append(" — ").append(ArtifactIntent065.label(s.kind)).append(" [odczyt]:\n").append(reports.getJSONObject(i).getJSONObject("result").getString("message"));}
  String tail=completedReplay?"\nTo zapisane wyniki z czasu wcześniejszego odczytu. Nie powtarzałem żadnego kroku.":"";
  if(!"done".equals(state.optString("phase"))){
   JSONObject attempted=observed.get("s"+(good+1));
   if(good<total&&attempted!=null&&!"verified".equals(attempted.optString("status")))out.append("\n").append(good+1).append(". ").append(steps.get(good).path).append(" [niepotwierdzony]:\n").append(attempted.optString("message"));
   tail="attempt_limit".equals(state.optString("reason"))?"\nOsiągnięto limit prób tego planu. Możesz go odrzucić i rozpocząć nowy.":"\nZatrzymałem plan przy niepotwierdzonym kroku lub limicie etapu. Po poprawieniu dostępności możesz napisać „Wznów plan”; zachowane wyniki nie będą powtarzane.";
  }
  if(a.fields.has(GoalRevision068.KEY)){JSONObject rev=a.fields.getJSONObject(GoalRevision068.KEY);tail+="\nZachowane wyniki pierwszych "+rev.getInt("prefix")+" kroków dotyczą wcześniejszego odczytu. Zmieniony niepotwierdzony plik: "+rev.getString("old")+" → "+rev.getString("new")+". Nie powtarzałem potwierdzonej części.";}
  if("done".equals(state.optString("phase"))&&good==total&&!completedReplay&&host.preference!=null&&host.scope.valid()){
   Goal original=interpret(MeasurementFollow067.sourceText(history,a.source));String correction=MeasurementFollow067.sourceText(history,a.fields.optString("metric_source068")),mode=GoalMetricPreference068.contrast(correction);
   if(original!=null&&original.reason.equals("size")&&!original.targets.isEmpty()&&mode!=null&&mode.equals(metricChoice(correction,original,original.targets))){
    boolean checked=true;for(Step step:steps)if(!kinds(mode,step.path).contains(step.kind))checked=false;
    if(checked)try{String raw=GoalMetricPreference068.remember(host.preference.load(),host.project,original.formats,mode,System.currentTimeMillis());if(raw!=null){host.preference.save(raw);tail+="\nZapamiętałem ten wybór pomiaru dla tego projektu. Przy podobnym celu zaproponuję go, ale poczekam na Twój wybór. Możesz napisać „Zapomnij wybór pomiaru”.";}}catch(Exception ignored){}
   }
  }
  JSONObject e=new JSONObject(scope.toString()).put("phase068","done".equals(state.optString("phase"))?"done":"paused").put("verified_count068",good).put("step_count068",total);
  return new TextWorkshop065.Result(out.append("\n").append(GAP).append(tail).toString(),e);
 }
}
