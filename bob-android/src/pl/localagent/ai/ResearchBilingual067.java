package pl.localagent.ai;
import java.util.*;
/** Exact multiword technical equivalents for one bounded search retry. */
final class ResearchBilingual067{
 static final String[][] PHRASES={
 {"odbicia w przestrzeni ekranu","screen space reflections"},
 {"renderowanie w przod","forward rendering"},{"renderowania w przod","forward rendering"},{"oprogramowanie open source","open source software"},
 {"sledzenie promieni","ray tracing"},{"sledzenia promieni","ray tracing"},{"kompresja tekstur","texture compression"},{"kompresji tekstur","texture compression"},
 {"animacja szkieletowa","skeletal animation"},{"animacji szkieletowej","skeletal animation"},{"renderowanie odroczone","deferred rendering"},{"renderowania odroczonego","deferred rendering"},
 {"mapy normalnych","normal maps"},{"map normalnych","normal maps"},{"mapowanie normalnych","normal mapping"},{"mapowania normalnych","normal mapping"},
 {"wymagania systemowe","system requirements"},{"wymagan systemowych","system requirements"},{"przezroczystosc alfa","alpha transparency"},{"przezroczystosci alfa","alpha transparency"},
 {"kompresja bezstratna","lossless compression"},{"kompresji bezstratnej","lossless compression"},{"szyfrowanie symetryczne","symmetric encryption"},{"szyfrowania symetrycznego","symmetric encryption"}};
 static final class Plan{final String target;final List<String> changes;Plan(String t,List<String> c){target=t;changes=c;}}
 static Plan plan(String q){
  if(q==null||ResearchRefine061.safe(q)==null||!q.matches("[\\p{L}\\p{N}_ .-]+"))return null;
  String[] words=q.split("\\s+"),low=new String[words.length];for(int i=0;i<words.length;i++)low[i]=ResearchPolicy.fold(words[i]);
  if(!Collections.disjoint(Arrays.asList(low),Arrays.asList("nie","bez","lub","albo","tylko","oprocz","versus","vs")))return null;
  List<String> out=new ArrayList<>(),changes=new ArrayList<>(),remain=new ArrayList<>();
  for(int i=0;i<words.length;){
   String[] selected=null;int n=0;
   for(String[] pair:PHRASES){String[] phrase=pair[0].split(" ");if(i+phrase.length<=words.length&&Arrays.equals(phrase,Arrays.copyOfRange(low,i,i+phrase.length))){selected=pair;n=phrase.length;break;}}
   if(selected==null){out.add(words[i]);remain.add(words[i]);i++;}else{changes.add(String.join(" ",Arrays.copyOfRange(words,i,i+n))+" → "+selected[1]);out.add(selected[1]);i+=n;}
  }
  if(changes.isEmpty()||changes.size()>2||ResearchPolicy.terms(String.join(" ",remain)).isEmpty())return null;
  String target=ResearchRefine061.safe(String.join(" ",out));if(target==null||target.equals(q))return null;
  Set<String> keys=PageEvidence.localKeys(target);return keys.isEmpty()||keys.size()>PageEvidence.MAX_QUERY_TERMS?null:new Plan(target,changes);
 }
}
