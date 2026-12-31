package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class CrashCompareReference069{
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
 static Scan scan(String s)throws IOException{
  if(s.indexOf('\0')>=0||(s.contains("-----BEGIN ")&&s.contains("PRIVATE KEY-----")))throw new IOException(BAD);
  if(s.startsWith("\uFEFF"))s=s.substring(1);
  String[] rows=s.isEmpty()?new String[0]:s.split("\\R",-1);int n=rows.length;if(n>0&&rows[n-1].isEmpty())n--;
  if(n>100000)throw new IOException(BAD);Scan r=new Scan();r.rows=n;
  for(int j=0;j<RULES.length;j++){Pattern pat=Pattern.compile(RULES[j][1],Pattern.CASE_INSENSITIVE);List<String> first=new ArrayList<>();r.lines.add(first);
   for(int i=0;i<n;i++)if(pat.matcher(rows[i]).find()){r.counts[j]++;if(first.size()<3)first.add(Integer.toString(i+1));}}
  return r;
 }
 static String line(List<String> l){return l.isEmpty()?"—":String.join(", ",l);}
 static String report(String a,String b)throws IOException{
  Scan x=scan(a),y=scan(b);StringBuilder out=new StringBuilder("Porównanie markerów awarii: pierwszy log "+x.rows+" wierszy, drugi "+y.rows+" wierszy.");boolean any=false;
  for(int i=0;i<RULES.length;i++){int p=x.counts[i],q=y.counts[i];if(p==0&&q==0)continue;any=true;int delta=q-p;out.append("\n• ").append(RULES[i][0]).append(": ").append(p).append(" → ").append(q).append(" (zmiana ").append(delta>=0?"+":"").append(delta).append("); wiersze pierwszego: ").append(line(x.lines.get(i))).append("; drugiego: ").append(line(y.lines.get(i))).append(".");
   if(q>0)out.append("\n  ").append(RULES[i][2]);}
  if(!any)out.append("\nNie rozpoznałem obsługiwanych markerów.");
  return out.append("\nTo liczba wierszy z markerami, nie liczba awarii. Logi mogą mieć różny zakres i powtórzenia; brak markera nie dowodzi naprawy. Nie pokazuję surowych danych ani nie zmieniam plików.").toString();
 }
}
