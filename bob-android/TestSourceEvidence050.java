package pl.localagent.ai;
public final class TestSourceEvidence050{
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  check(SourceEvidence050.requested("Pokaż ostatnią poprawkę"));
  check(!SourceEvidence050.requested("Napisz poradnik pokaż ostatnią poprawkę"));
  String s=SourceEvidence050.summary("demo.txt","same\r\nold\r\n","same\nnew\n",true);
  check(s.contains("Zapis potwierdzony")&&s.contains("− 2: old")&&s.contains("+ 2: new"));
  s=SourceEvidence050.summary("demo.txt","password = secret-value\n".repeat(12),"new",false);
  check(!s.contains("secret-value")&&s.contains("ukryto wiersz")&&s.contains("dalsze 7"));
  System.out.println("PASS: verified and pending source lines, bounded private redaction, explicit read-only intent");
 }
}
