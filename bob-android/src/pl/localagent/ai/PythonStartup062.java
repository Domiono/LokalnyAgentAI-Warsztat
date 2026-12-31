package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class PythonStartup062{
 static final String BAD="Nie potwierdziłem pliku startowego Python. Wskaż .py w wybranym projekcie.";
 static final Set<String> STD=new HashSet<>(Arrays.asList("abc argparse ast asyncio base64 bisect builtins calendar collections concurrent contextlib copy csv dataclasses datetime decimal enum functools glob gzip hashlib heapq hmac html http importlib inspect io itertools json logging math multiprocessing os pathlib pickle platform queue random re secrets shutil signal socket sqlite3 statistics string struct subprocess sys tempfile threading time traceback types typing unittest urllib uuid warnings xml zipfile zlib".split(" ")));
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz),?\\s+(?:co\\s+jest\\s+potrzebne\\s+do|czego\\s+brakuje\\s+do)\\s+uruchomienia\\s+([A-Za-z0-9_./-]{1,140}\\.py)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static String norm(String x){return x.toLowerCase(Locale.ROOT).replaceAll("[-_.]+","-");}
 static String alias(String root){switch(root){case "PIL":return "pillow";case "yaml":return "pyyaml";case "cv2":return "opencv-python";case "bs4":return "beautifulsoup4";case "sklearn":return "scikit-learn";default:return norm(root);}}
 interface Read{String read(String p)throws Exception;}
 interface Exists{boolean exists(String p)throws Exception;}
 static String list(Set<String> s){List<String> x=new ArrayList<>(s);return String.join(", ",x.subList(0,Math.min(x.size(),15)));}
 static String run(String entry,Read read,Exists exists)throws Exception{return run(entry,read,exists,null);}
 static String run(String entry,Read read,Exists exists,Set<String> resultUnknown)throws Exception{
  if(!SceneSummary053.printable("res://"+entry)||!exists.exists(entry))throw new IOException(BAD);
  Set<String> deps=new HashSet<>();boolean partial=false,have=true;
  try{String b=read.read("requirements.txt");for(String x:b.split("\\R")){String l=x.trim();if(l.isEmpty()||l.startsWith("#"))continue;Matcher m=Dependencies055.PY_SPEC.matcher(l);if(m.matches()&&Dependencies055.visible(m.group(1)))deps.add(norm(m.group(1)));else partial=true;}}
  catch(Exception e){have=false;partial=true;}
  ArrayDeque<String> q=new ArrayDeque<>();q.add(entry);Set<String> seen=new HashSet<>(),declared=new TreeSet<>(),unknown=new TreeSet<>(),std=new TreeSet<>();List<String> relative=new ArrayList<>();int ambiguous=0,total=0;
  while(!q.isEmpty()&&seen.size()<60){String p=q.remove();if(!seen.add(p))continue;
   try{String s=read.read(p);total+=s.getBytes(java.nio.charset.StandardCharsets.UTF_8).length;if(total>2*1024*1024){partial=true;break;}
    if(s.contains("\"\"\"")||s.contains("'''")||s.contains("-----BEGIN ")&&s.contains("PRIVATE KEY-----")){partial=true;continue;}
    String[] lines=s.split("\\R");int n=0;for(int i=0;i<lines.length;i++){if(i>=5000||n>=100){partial=true;break;}String l=lines[i];Matcher m=PythonImports052.IMPORT.matcher(l);if(!m.matches())m=PythonImports052.FROM.matcher(l);if(!m.matches()){if(Pattern.compile("^\\s*(?:from|import)\\s+|\\b(?:__import__|import_module)\\s*\\(").matcher(l).find())partial=true;continue;}n++;
     String mod=m.group(1);if(!Dependencies055.visible(mod)){partial=true;continue;}Set<String> candidates=new LinkedHashSet<>();
     try{for(String v:PythonImports052.options(p,mod))if(SceneSummary053.printable("res://"+v)&&exists.exists(v))candidates.add(v);}catch(Exception e){partial=true;continue;}
     if(candidates.size()==1){if(q.size()<500)q.add(candidates.iterator().next());else partial=true;}
     else if(candidates.size()>1){ambiguous++;partial=true;}
     else if(mod.startsWith("."))relative.add(p+":"+(i+1)+" — "+mod);
     else{String root=mod.split("\\.")[0];if(STD.contains(root))std.add(root);else if(deps.contains(alias(root)))declared.add(root);else unknown.add(root);}
    }
   }catch(Exception e){partial=true;}
  }
  if(resultUnknown!=null&&have)resultUnknown.addAll(unknown);
  StringBuilder out=new StringBuilder("Start Python: sprawdzone lokalne pliki "+seen.size()+". requirements.txt: "+(have?"odczytano":"nie potwierdzono")+".\nRozpoznane standardowe importy: "+std.size()+"; zgodne nazwy z deklaracją: "+declared.size()+"; bez potwierdzonej deklaracji: "+unknown.size()+"; względne bez lokalnego kandydata: "+relative.size()+"; niejednoznaczne: "+ambiguous+".");
  if(!declared.isEmpty())out.append("\n• Deklarowane: ").append(list(declared)).append(".");
  if(!unknown.isEmpty())out.append("\n• Do sprawdzenia: ").append(list(unknown)).append(".");
  for(String v:relative.subList(0,Math.min(10,relative.size())))out.append("\n• ").append(v);
  if(partial||!q.isEmpty()||Math.max(Math.max(declared.size(),unknown.size()),relative.size())>15)out.append("\nZakres niepełny: złożone/dynamiczne importy, deklaracje lub limity.");
  return out.append("\nTo kandydaci na podstawie jawnych importów i nazw pakietów, nie dowód braku instalacji ani zgodności wersji. Nie uruchomiłem kodu, nie instalowałem i nie zmieniłem plików.").toString();
 }
}
