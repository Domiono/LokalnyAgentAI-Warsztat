package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Keep full actual bounded pricing passages and hold calculations when context is incomplete. */
final class ResearchPriceContext069 {
 static final Pattern PRICE_CUE=Pattern.compile("\\b(?:price|pricing|cost|cena|ceny|koszt|plan|subscription|abonament|oplat\\w*)\\b",Pattern.CASE_INSENSITIVE);
 static final class Result {final List<String> quotes;final boolean uncertain;Result(List<String> q,boolean u){quotes=q;uncertain=u;}}
 static Result select(JSONObject row,String topic,String[] aliases){
  List<String> body=ResearchAudit059.passages(row),quotes=new ArrayList<>();Set<String> keys=ResearchPair062.words(topic);ResearchNumbers066 required=new ResearchNumbers066(topic);
  boolean uncertain=false;
  for(String v:body){
   Set<String> words=ResearchPair062.words(v);String folded=NaturalChat.fold(v);
   boolean match=words.containsAll(keys)&&required.permits(v),criterion=false;
   for(String alias:aliases)if(words.containsAll(ResearchPair062.words(alias)))criterion=true;
   boolean currency=ResearchPriceTotal064.CURRENCY.matcher(folded).find();
   if(match&&(criterion||currency)){
    if(!quotes.contains(v))quotes.add(v);
    if(v.length()>=300||!Pattern.compile("[^.]\\.$|[!?]$").matcher(v).find())uncertain=true;
   }else if(ResearchPriceTotal064.AMBIGUOUS.matcher(folded).find()&&(criterion||PRICE_CUE.matcher(folded).find()||currency))uncertain=true;
  }
  return new Result(new ArrayList<>(quotes.subList(0,Math.min(3,quotes.size()))),uncertain||quotes.size()>3||body.size()>=32);
 }
}
