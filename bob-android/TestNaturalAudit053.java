package pl.localagent.ai;
import java.util.*;
final class TestNaturalAudit053{
 public static void main(String[] args){
  for(String t:Arrays.asList("Czy w projekcie są błędy składniowe?","Sprawdź, czy w plikach projektu są błędy składni","Możesz sprawdzić, czy w moim projekcie są błędy składniowe?"))if(!Arrays.equals(ProjectAudit052.command(t),new String[]{"syntax"}))throw new AssertionError(t);
  for(String t:Arrays.asList("Czy w projekcie są duplikaty plików?","Sprawdź, czy w moim projekcie są powtarzające się pliki","Znajdź identyczne pliki w projekcie"))if(!Arrays.equals(ProjectAudit052.command(t),new String[]{"duplicates"}))throw new AssertionError(t);
  for(String t:Arrays.asList("Usuń identyczne pliki w projekcie","Czy potrafisz sprawdzić, czy w projekcie są błędy składni?","Czy w projekcie są błędy podczas uruchamiania?","Napraw, czy w projekcie są błędy składniowe"))if(ProjectAudit052.command(t)!=null)throw new AssertionError(t);
  System.out.println("PASS ordinary requested read-only local audit questions, deletion and runtime/repair intent not silently selected");
 }
}
