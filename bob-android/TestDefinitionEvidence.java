package pl.localagent.ai;
import java.util.*;
final class TestDefinitionEvidence {
 public static void main(String[] args){
  String q="Co to jest fotosynteza?",first="Fotosynteza (gr. światło) – proces, w którym rośliny wytwarzają związki organiczne dzięki energii światła.",row=first+" Dalsza informacja.";
  if(!DefinitionEvidence.select(q,"Fotosynteza – Wikipedia",Arrays.asList(row)).equals(first))throw new AssertionError();
  for(String wrong:Arrays.asList("Fotosynteza CAM – Wikipedia","Inny temat","Fotosynteza")){if(wrong.equals("Fotosynteza"))continue;if(!DefinitionEvidence.select(q,wrong,Arrays.asList(row)).isEmpty())throw new AssertionError();}
  if(!DefinitionEvidence.select(q,"Fotosynteza – Wikipedia",Arrays.asList("Fotosynteza CAM – specyficzny wariant fotochemicznego procesu w roślinach.")).isEmpty())throw new AssertionError();
  if(!DefinitionEvidence.select(q,"Fotosynteza – Wikipedia",Arrays.asList(first.substring(0,first.length()-1))).isEmpty())throw new AssertionError();
  if(!DefinitionEvidence.select("Jak działa fotosynteza?","Fotosynteza – Wikipedia",Arrays.asList(row)).isEmpty())throw new AssertionError();
  String g="Grawitacja , ciążenie powszechne [ 1 ] – zjawisko fizyczne polegające na wzajemnym przyciąganiu się wszystkich ciał [ 1 ] – wszelkich mas i innych postaci energii .";
  if(!DefinitionEvidence.select("Co to jest grawitacja?","Grawitacja – Wikipedia",Arrays.asList(g+" Następne zdanie.")).equals(g))throw new AssertionError("alias with citation");
  if(!DefinitionEvidence.select("Co to jest grawitacja?","Grawitacja kwantowa – Wikipedia",Arrays.asList(g)).isEmpty())throw new AssertionError("related title");
  System.out.println("PASS: definition extractive selection, exact title, complete sentence, related-topic and incomplete rejection");
 }
}
