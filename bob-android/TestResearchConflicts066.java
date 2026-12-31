package pl.localagent.ai;
import java.util.*;
final class TestResearchConflicts066{
 static void check(boolean yes,String message){if(!yes)throw new AssertionError(message);}
 public static void main(String[] args){
  String claim="Silnik Gamma obsługuje format XYZ";String[] expected={claim,"2"};
  check(Arrays.equals(ResearchConflicts066.request("Czy te źródła potwierdzają, że "+claim+"?"),expected),"natural saved claim");
  check(ResearchConflicts066.request("Czy te źródła potwierdzają, że mój projekt działa normalnie?").length==0,"privacy");
  check(ResearchConflicts066.request("Czy źródła są niezależne?")==null,"existing review preserved");
  check("yes".equals(ResearchConflicts066.polarity(claim+".",claim,2)),"literal support");
  check("no".equals(ResearchConflicts066.polarity("Silnik Gamma nie obsługuje formatu XYZ.",claim,2)),"Polish genitive negation");
  for(String row:new String[]{"Silnik Gamma może obsługiwać format XYZ w wybranych przypadkach.","Silnik Gamma nie obsługuje formatów XYZ.","Silnik Gamma nie obsługuje formatu XYZ..","Silnik Gamma nie obsługuje formatu ABC.","Ktoś napisał: Silnik Gamma obsługuje format XYZ.","Silnik Gamma nie zawsze obsługuje formatu XYZ."})check(ResearchConflicts066.polarity(row,claim,2)==null,"unresolved "+row);
  System.out.println("PASS Java saved-source claim planner/polarity: literal, Polish negation, qualifiers/other object/ambiguous text held");
 }
}
