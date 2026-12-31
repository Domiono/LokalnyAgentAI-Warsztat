package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Exact clause-to-observable host binder. Never reads or dispatches files. */
final class PairedGoal068{
 static final String[][] SCHEMAS={
  {"hash","hash",null,"\\b(?:sha-?256|sum\\w* kontroln\\w*|skrot\\w* kryptograficzn\\w*|odcisk\\w* kryptograficzn\\w*)\\b","sha-?256|sum\\w*|kontroln\\w*|skrot\\w*|kryptograficzn\\w*|odcisk\\w*"},
  {"png","dimensions",".png","\\b(?:wymiar\\w*|szerokosc\\w*|wysokosc\\w*|rozdzielczosc\\w*)\\b","wymiar\\w*|szerokosc\\w*|wysokosc\\w*|rozdzielczosc\\w*|piksel\\w*"},
  {"glb","dimensions",".glb","\\b(?:wymiar\\w*|szerokosc\\w*|wysokosc\\w*|glebokosc\\w*)\\b","wymiar\\w*|szerokosc\\w*|wysokosc\\w*|glebokosc\\w*|siatk\\w*|metr\\w*"},
  {"glbmeta","metadata",".glb","\\b(?:metadan\\w*|trojkat\\w*|material\\w*|tekstur\\w*|prymityw\\w*|animacj\\w*)\\b","metadan\\w*|trojkat\\w*|material\\w*|tekstur\\w*|prymityw\\w*|animacj\\w*|szacowan\\w*|siatk\\w*"},
  {"csvstructure","structure",".csv","\\b(?:separator\\w*|kolumn\\w*|rekord\\w*|(?:pust\\w*|powtorzon\\w*) naglowk\\w*)\\b","separator\\w*|kolumn\\w*|rekord\\w*|naglowk\\w*|pust\\w*|powtorzon\\w*|niezgodn\\w*"},
  {"json","structure",".json","\\b(?:duplikat\\w*|powtorzon\\w*|powtarz\\w*)\\b","duplikat\\w*|powtorzon\\w*|powtarz\\w*|klucz\\w*"},
  {"wav","audio",".wav","\\b(?:probk\\w*|probek|kanal\\w*|czestotliwosc\\w*|rms|szczyt\\w*|czas trwania)\\b","probk\\w*|probek|kanal\\w*|czestotliwosc\\w*|hz|rms|szczyt\\w*|granic\\w*|zakres\\w*|czas|trwania|sekund\\w*"},
  {"zip","health",".zip","\\b(?:wpis\\w*|katalog\\w*|szyfrowan\\w*|dowiazani\\w*)\\b","wpis\\w*|katalog\\w*|szyfrowan\\w*|dowiazani\\w*"},
 };
 static final Set<String> NEUTRAL=new HashSet<>(Arrays.asList("3d a archiwum audio chce chcialabym chcialbym csv czy dane danych dla do dzwiek dzwieku glb grafika grafiki i ile ilosc ilosci interesuja interesuje jaka jaki jakich jakie jakiego jest json kolei ktora ktore ktory liczba liczbe liczbie liczby ma maja mi mnie model modelu moglabys moglbys na nagrania nagranie najpierw nastepnie natomiast o oblicz obliczyc obraz obrazu od oraz paczka paczki plik pliki plikow pliku png podaj pokaz pokazac policz policzyc poprosze potem potrzebowalabym potrzebowalbym potrzebuje powiedz poznac pozniej prosilabym prosilbym prosze rowniez sa sie sprawdz sprawdzic takze tez ustal ustalic w wav wiedziec z zalezy zas zdjecia zdjecie zip zmierz zmierzyc znac".split(" ")));
 static final Pattern COUNT=Pattern.compile("\\b(?:ile|liczb\\w*|ilosc\\w*)\\b");
 static final Pattern SIGNAL=Pattern.compile("\\b(?:chce|chcialbym|chcialabym|poprosze|prosilbym|prosilabym|potrzebuje|zalezy|moglbys|moglabys|podaj|pokaz|sprawdz\\w*|ustal|oblicz|policz|zmierz|powiedz|interesuj\\w*|ocen\\w*|brzmi\\w*|wyglada\\w*|czy|jak\\w*|ile|liczb\\w*|ilosc\\w*)\\b");
 static final Pattern SHARED=Pattern.compile("\\b(?:ich|obu|obydwu|wszystk\\w*|obydwa|oba|obie|czy sa)\\b");
 static final Pattern SEPARATOR=Pattern.compile("[,;]\\s*(?:a\\s+|potem\\s+|nastepnie\\s+|natomiast\\s+|zaś\\s+|zas\\s+|z kolei\\s+)?|\\s+(?:i|oraz|a|potem|nastepnie|następnie|później|natomiast|zaś|zas|z kolei)\\s+",Pattern.CASE_INSENSITIVE|Pattern.UNICODE_CASE);
 static final Pattern NO_GOAL=Pattern.compile("\\b(?:cytat|przykladow\\w*|bez otwierania|nie odczytuj|nie czytaj|nie otwieraj|porown\\w*|taki sam|taka sama|identyczn\\w*|w przyszlosci|moglbym|moglabym|gdybym|jak to zrobic|jak (?:sprawdzic|obliczyc|policzyc|zmierzyc|ustalic|odczytac|rozpoznac|poznac))\\b");
 static final Pattern WORDS=Pattern.compile("[a-z0-9-]+");

 static final class Metric{String kind;boolean cue,ask;Metric(String k,boolean c,boolean a){kind=k;cue=c;ask=a;}}
 static Metric metric(String span,String path){
  String text=GoalFlow068.norm(GoalFlow068.NEGATED.matcher(NaturalChat.fold(span.replace(path,""))).replaceAll(" "));String ext=GoalFlow068.ext(path);List<String> matches=new ArrayList<>();boolean cue=false;
  for(String[] row:SCHEMAS){String kind=row[0],suffix=row[2];if(suffix!=null&&!suffix.equals(ext)||!Pattern.compile(row[3]).matcher(text).find())continue;cue=true;
   if(Arrays.asList("glbmeta","zip").contains(kind)&&!COUNT.matcher(text).find()&&!GoalFlow068.cue(text,"\\bmetadan\\w*\\b"))continue;
   if(kind.equals("csvstructure")&&!COUNT.matcher(text).find()&&!GoalFlow068.cue(text,"\\bseparator\\w*\\b"))continue;
   if(kind.equals("json")&&!GoalFlow068.cue(text,"\\bklucz\\w*\\b"))continue;
   if(kind.equals("glbmeta")&&GoalFlow068.cue(text,"\\b(?:wymiar\\w*|szerokosc\\w*)\\b"))continue;
   boolean full=text.matches("[a-z0-9\\s,.;:!?-]+");Matcher words=WORDS.matcher(text);while(words.find()){String w=words.group();if(!NEUTRAL.contains(w)&&!w.matches(row[4])){full=false;break;}}
   if(full)matches.add(kind);
  }boolean own=GoalFlow068.cue(text,"^(?:(?:a|i|oraz|natomiast|zas|z kolei)\\s+)?(?:dla|w pliku|z pliku)\\b");return new Metric(matches.size()==1?matches.get(0):null,cue,SIGNAL.matcher(text).find()||own);
 }
 static boolean compatible(String kind,String path){if(kind==null||!GoalFlow068.lexical(path))return false;for(String[] row:SCHEMAS)if(kind.equals(row[0]))return (row[2]==null||row[2].equals(GoalFlow068.ext(path)))&&GoalFlow068.kinds(row[1],path).equals(Collections.singletonList(kind));return false;}
 static GoalFlow068.Goal hold(){return new GoalFlow068.Goal("hold",Collections.emptyList(),Collections.emptyList(),"paired_scope");}
 static GoalFlow068.Goal interpret(String text){
  if(text==null||text.trim().isEmpty())return null;List<String> paths=GoalFlow068.paths(text);List<int[]> bounds=new ArrayList<>();Matcher m=ArtifactIntent065.PATH.matcher(text);while(m.find())bounds.add(new int[]{m.start(),m.end()});
  if(paths.size()<2||paths.size()>GoalFlow068.MAX_TARGETS)return null;
  String raw=ArtifactIntent065.PATH.matcher(NaturalChat.fold(text)).replaceAll(" "),beforeRisk=GoalFlow068.NEGATED.matcher(raw).replaceAll(" ").replaceAll("\\bwykonaj (?:lokalne |podstawowe )?(?:sprawdzenie|analize|kontrole)\\b","sprawdz");int risk=beforeRisk.length();
  for(Pattern blocker:Arrays.asList(GoalFlow068.WRITE,GoalFlow068.EXTERNAL,GoalFlow068.SECOND,GoalFlow068.COMPARE,NO_GOAL)){Matcher first=blocker.matcher(beforeRisk);if(first.find())risk=Math.min(risk,first.start());}
  if(risk<beforeRisk.length()){String prefix=beforeRisk.substring(0,risk);if(SIGNAL.matcher(prefix).find())for(String[] row:SCHEMAS)if(Pattern.compile(row[3]).matcher(prefix).find())return hold();}
  if(bounds.size()!=paths.size())return null;
  List<Integer> cuts=new ArrayList<>();cuts.add(0);
  for(int i=1;i<bounds.size();i++){int end=bounds.get(i-1)[1],start=bounds.get(i)[0];Matcher sep=SEPARATOR.matcher(text.substring(end,start));int last=-1;while(sep.find())last=sep.start();if(last<0)return null;cuts.add(end+last);}cuts.add(text.length());
  List<Metric> metrics=new ArrayList<>();boolean anyCue=false;for(int i=0;i<paths.size();i++){String path=paths.get(i),span=text.substring(cuts.get(i),cuts.get(i+1)).replaceAll("^[ ,;]+|[ ,;]+$","");if(!GoalFlow068.paths(span).equals(Collections.singletonList(path)))return null;Metric x=metric(span,path);if(!x.cue&&!x.ask)return null;anyCue|=x.cue;metrics.add(x);}
  String f=NaturalChat.fold(text);if(!anyCue&&(SHARED.matcher(f).find()||GoalFlow068.RUNTIME.matcher(f).find()))return null;
  String clean=GoalFlow068.NEGATED.matcher(f).replaceAll(" ");if(!GoalFlow068.validText(text))return hold();for(String p:paths)if(!GoalFlow068.lexical(p))return hold();
  for(Pattern blocked:Arrays.asList(GoalFlow068.ADVICE,GoalFlow068.NONREAD,GoalFlow068.WRITE,GoalFlow068.EXTERNAL,GoalFlow068.SECOND,GoalFlow068.RUNTIME,GoalFlow068.COMPARE,NO_GOAL))if(blocked.matcher(clean).find())return hold();if(Pattern.compile("[„“”`«»\"]").matcher(text).find())return hold();
  List<String> kinds=new ArrayList<>();List<String> formats=new ArrayList<>();for(int i=0;i<paths.size();i++){String p=paths.get(i),k=metrics.get(i).kind;if(!compatible(k,p))return hold();kinds.add(k);String ext=GoalFlow068.ext(p);if(!formats.contains(ext))formats.add(ext);}
  if(new HashSet<>(kinds).size()<2)return null;GoalFlow068.Goal result=new GoalFlow068.Goal("paired",paths,formats,"");result.paired=kinds;return result;
 }
}
