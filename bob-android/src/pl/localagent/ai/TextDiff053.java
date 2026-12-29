package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Bounded LCS line-level differences, redacts before showing preview. */
final class TextDiff053{
 static final String PATH="([A-Za-z0-9_./-]{1,160}\\.[A-Za-z0-9]{1,8})";
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:pokaż|pokaz)\\s+(?:różnice|roznice)\\s+tekstowe\\s+(?:plików|plikow)\\s+"+PATH+"\\s+(?:i|oraz)\\s+"+PATH+"[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static String[] lines(String s){if(s.isEmpty())return new String[0];String[] a=s.split("\\r\\n|\\r|\\n",-1);return s.endsWith("\n")||s.endsWith("\r")?Arrays.copyOf(a,a.length-1):a;}
 static String preview(String s){String safe=ProjectReadPolicy.scrub(s);return safe.substring(0,Math.min(120,safe.length()));}
 static String report(String a,String b){
  if(a.contains("-----BEGIN ")&&a.contains("PRIVATE KEY-----")||b.contains("-----BEGIN ")&&b.contains("PRIVATE KEY-----"))return "Plik może zawierać prywatny klucz; nie pokazuję treści.";
  String[] x=lines(a),y=lines(b);int n=x.length,m=y.length;if(n>400||m>400)return "Porównanie tekstowe ograniczam do 400 wierszy w każdym pliku. Użyj krótszych modułów.";
  int[][] dp=new int[n+1][m+1];for(int i=n-1;i>=0;i--)for(int j=m-1;j>=0;j--)dp[i][j]=x[i].equals(y[j])?1+dp[i+1][j+1]:Math.max(dp[i+1][j],dp[i][j+1]);
  int i=0,j=0,removed=0,added=0;List<String> shown=new ArrayList<>();
  while(i<n||j<m){
   if(i<n&&j<m&&x[i].equals(y[j])){i++;j++;continue;}
   if(i<n&&(j==m||dp[i+1][j]>=dp[i][j+1])){removed++;if(shown.size()<20)shown.add("- A:"+(i+1)+": "+preview(x[i]));i++;}
   else{added++;if(shown.size()<20)shown.add("+ B:"+(j+1)+": "+preview(y[j]));j++;}
  }
  return "Różnice tekstowe: usunięte z A "+removed+"; dodane w B "+added+"; wspólne wiersze "+dp[0][0]+"."+(shown.isEmpty()?"":"\n"+String.join("\n",shown))+(added+removed>20?"\nPokazano pierwszych 20 zmian.":"")+"\nPorównuję treść wierszy, nie zakończenia linii ani układ plików binarnych. Nie uruchamiam ani nie zmieniam kodu.";
 }
}
