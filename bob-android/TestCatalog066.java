package pl.localagent.ai;
import java.nio.charset.StandardCharsets;
import java.util.Base64;
public final class TestCatalog066{
 static void need(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  need("batch66:menu".equals(ToolCatalog058.request("Pokaż nowe polecenia")));need("batch65:menu".equals(ToolCatalog058.request("Pokaż polecenia 0.65")));need("batch64:menu".equals(ToolCatalog058.request("Pokaż polecenia 0.64")));
  String[][] menu=ToolCatalog058.rows("batch66:menu");need(menu.length==8);
  int n=0;
  for(String[] m:menu){String cat=ToolCatalog058.request(m[1]);need(cat.startsWith("batch66:"));System.out.println(cat+"|"+encode(m[0])+"|"+encode(m[1]));
   String[][] rows=ToolCatalog058.rows(cat);need(rows.length<=8);n+=rows.length;
   for(String[] row:rows){need(row[1].length()<=300);System.out.println(cat+"|"+encode(row[0])+"|"+encode(row[1]));}
  }
  need(n==49);need(ToolCatalog058.rows("search:doboru narzedzi").length==2);
 }
 static String encode(String s){return Base64.getEncoder().encodeToString(s.getBytes(StandardCharsets.UTF_8));}
}
