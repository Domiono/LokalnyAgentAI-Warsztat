package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class CrashCompare062{
 static final String BAD="Wybierz dwa różne pliki .log lub .txt z folderu projektu, maks. 2 MiB każdy. Nie odczytuję ścieżek spoza projektu.";
 static final String PATH="([A-Za-z0-9_./-]{1,140}\\.(?:log|txt))";
 static final Pattern REQ=Pattern.compile("(?iu)(?:porównaj|porownaj|zestaw)\\s+(?:awarie|błędy|bledy)\\s+w\\s+logach\\s+"+PATH+"\\s+(?:i|oraz|z)\\s+"+PATH+"[?!]?");
 static final String[][] RULES={
 {"Pamięć (OOM)","\\b(?:OutOfMemoryError|std::bad_alloc|VK_ERROR_OUT_OF_DEVICE_MEMORY|GL_OUT_OF_MEMORY|out of memory|failed to allocate memory)\\b","Sprawdź szczytowe użycie pamięci i wczytywane zasoby."},
 {"Błąd natywny","\\b(?:SIGSEGV|SIGABRT|SIGBUS|SEGV_MAPERR|SEGV_ACCERR)\\b","Potrzebny jest pełny stos z symbolami dla dokładnego wydania."},
 {"Utrata urządzenia graficznego","\\b(?:VK_ERROR_DEVICE_LOST|GL_CONTEXT_LOST|EGL_CONTEXT_LOST)\\b","Sprawdź wersję sterownika, renderer i scenę reprodukcji."},
 {"Błąd parsowania lub kompilacji","\\b(?:Parse Error|Parser Error|SyntaxError|Compilation failed|Shader compilation failed)\\b","Sprawdź wskazany plik i wiersz w tej samej wersji."},
 {"Brak zasobu","\\b(?:Failed loading resource|Cannot open resource|Resource not found|FileNotFoundException|FileNotFoundError)\\b","Sprawdź rzeczywiste ścieżki w tym samym wydaniu."},
 {"Brak odpowiedzi (ANR)","\\b(?:ANR in|Application Not Responding|Input dispatching timed out)\\b","Sprawdź blokowanie głównego wątku i czas klatki."}};
 static String[] request(String t){Matcher m=REQ.matcher(t.trim());if(!m.matches())return null;String a=m.group(1),b=m.group(2);return !a.equalsIgnoreCase(b)&&SceneSummary053.printable("res://"+a)&&SceneSummary053.printable("res://"+b)?new String[]{a,b}:new String[0];}
 static final class Scan{int rows;int[] counts=new int[RULES.length];List<List<String>> lines=new ArrayList<>();}
 static final Pattern LINE_BREAK=Pattern.compile("\\R");
 static final Pattern[] PATTERNS=new Pattern[RULES.length];
 static{for(int j=0;j<RULES.length;j++)PATTERNS[j]=Pattern.compile(RULES[j][1],Pattern.CASE_INSENSITIVE);}
 static void line(Scan r,Matcher[] matchers,String source,int start,int end)throws IOException{
  if(++r.rows>100000)throw new IOException(BAD);
  // Android ICU's region() resets the native input for the entire log.
  // Isolate only this row once: exact previous word boundaries, O(row bytes)
  // reset, reusable compiled matchers, and no retained array of all lines.
  String row=source.substring(start,end);
  for(int j=0;j<matchers.length;j++)if(matchers[j].reset(row).find()){
   r.counts[j]++;List<String> first=r.lines.get(j);if(first.size()<3)first.add(Integer.toString(r.rows));
  }
 }
 static Scan scan(String s)throws IOException{
  if(s.indexOf('\0')>=0||(s.contains("-----BEGIN ")&&s.contains("PRIVATE KEY-----")))throw new IOException(BAD);
  if(s.startsWith("\uFEFF"))s=s.substring(1);
  Scan r=new Scan();Matcher[] matchers=new Matcher[RULES.length];
  for(int j=0;j<RULES.length;j++){r.lines.add(new ArrayList<>());matchers[j]=PATTERNS[j].matcher("").useTransparentBounds(false);}
  Matcher boundary=LINE_BREAK.matcher(s);int start=0;
  while(boundary.find()){line(r,matchers,s,start,boundary.start());start=boundary.end();}
  if(start<s.length())line(r,matchers,s,start,s.length());
  return r;
 }
 static String line(List<String> l){return l.isEmpty()?"—":String.join(", ",l);}
 static String report(String a,String b)throws IOException{return report(scan(a),scan(b));}
 static String report(Scan x,Scan y){StringBuilder out=new StringBuilder("Porównanie markerów awarii: pierwszy log "+x.rows+" wierszy, drugi "+y.rows+" wierszy.");boolean any=false;
  for(int i=0;i<RULES.length;i++){int p=x.counts[i],q=y.counts[i];if(p==0&&q==0)continue;any=true;int delta=q-p;out.append("\n• ").append(RULES[i][0]).append(": ").append(p).append(" → ").append(q).append(" (zmiana ").append(delta>=0?"+":"").append(delta).append("); wiersze pierwszego: ").append(line(x.lines.get(i))).append("; drugiego: ").append(line(y.lines.get(i))).append(".");
   if(q>0)out.append("\n  ").append(RULES[i][2]);}
  if(!any)out.append("\nNie rozpoznałem obsługiwanych markerów.");
  return out.append("\nTo liczba wierszy z markerami, nie liczba awarii. Logi mogą mieć różny zakres i powtórzenia; brak markera nie dowodzi naprawy. Nie pokazuję surowych danych ani nie zmieniam plików.").toString();
 }
}
