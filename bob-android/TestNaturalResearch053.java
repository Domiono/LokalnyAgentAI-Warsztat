package pl.localagent.ai;
import java.util.*;
final class TestNaturalResearch053{
 public static void main(String[] args){
  Map<String,String> cases=new LinkedHashMap<>();
  cases.put("Chcę się dowiedzieć, co to jest fotosynteza?","fotosynteza");
  cases.put("Chciałbym wiedzieć, jak działa silnik elektryczny?","silnik elektryczny");
  cases.put("Czy wiesz, kiedy wynaleziono telefon?","wynaleziono telefon");
  cases.put("Czy mógłbyś mi powiedzieć, czym jest grawitacja?","grawitacja");
  cases.put("Możesz mi powiedzieć, co to jest fotosynteza?","fotosynteza");
  cases.put("Chciałabym się dowiedzieć: co to jest energia?","energia");
  for(Map.Entry<String,String> e:cases.entrySet())if(!e.getValue().equals(ResearchPolicy.query(e.getKey())))throw new AssertionError(e.getKey());
  for(String t:Arrays.asList("Chcę się dowiedzieć, gdzie mieszka Jan Kowalski","Czy wiesz, co to jest mój token?","Chciałbym wiedzieć, ile mam pieniędzy","Czy wiesz, jak działa mój plik?","Czy wiesz, jak działa C:/prywatny.py","Czy wiesz, jak działa bob","Chcę się dowiedzieć, co to jest rentmor.pl","Możesz mi powiedzieć, gdzie mieszka Adam","Chcę się dowiedzieć, napisz bajkę","Czy wiesz, co to jest hasło?"))if(ResearchPolicy.query(t)!=null)throw new AssertionError(t);
  System.out.println("PASS natural Polish question wrappers, 6 public routes and 10 private/local/non-research exclusions");
 }
}
