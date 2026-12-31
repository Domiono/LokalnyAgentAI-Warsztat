package pl.localagent.ai;
import java.math.*;
import java.util.*;
import java.util.regex.*;
import java.net.URI;
import org.json.*;
final class ResearchPriceTotal064{
 static final String HOLD="Nie mam jednoznacznej ceny miesięcznej z poprzednich odczytów. Najpierw zapytaj o cenę jednego publicznego programu.";
 static final String AMBIG="Odczyty zawierają niejednoznaczne lub różne ceny miesięczne. Nie wybieram jednej kwoty ani nie przeliczam jej.";
 static final Pattern AMOUNT=Pattern.compile("(?<![0-9.,+\\-])([0-9]{1,7}(?:[.,][0-9]{1,2})?)\\s*(pln|zl|eur|usd)\\s*(?:/\\s*(?:miesiac|mies\\.?|month|mo\\.?\\b)|(?:na|za|per)\\s+(?:miesiac|month)|miesiecznie|monthly)(?!\\w)");
 static final Pattern CURRENCY=Pattern.compile("(?<!\\w)(?:pln|zl|eur|usd)(?!\\w)|[$€£]");
 static final Pattern AMBIGUOUS=Pattern.compile("\\b(?:od|from|starting|up to|do|not|nie|instead|zamiast|excluding|without|bez|discount|promotion|promo|rabat\\w*|promoc\\w*|trial|probn\\w*|first|pierwsz\\w*|tier|per user|per seat|za uzytkownika|na uzytkownika|rocznie|annual\\w*|year\\w*|lub|or)\\b|\\d\\s*[-–—]\\s*\\d|\\d\\s+\\d");
 static Integer request(String text){
  if(text==null||text.length()>120)return null;
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(t.matches("(?:a )?ile (?:to )?(?:bedzie )?(?:kosztowac )?(?:rocznie|za rok|przez rok)"))return 12;
  Matcher m=Pattern.compile("(?:a )?ile (?:to )?(?:bedzie )?(?:kosztowac )?(?:za|przez) ([1-9][0-9]?) mies(?:iecy|iace|iac)").matcher(t);
  return m.matches()&&Integer.parseInt(m.group(1))<=36?Integer.parseInt(m.group(1)):null;
 }
 static String[] extract(String q){
  String t=NaturalChat.fold(q).replaceAll("\\s+"," ");
  Matcher c=CURRENCY.matcher(t);if(AMBIGUOUS.matcher(t).find()||!c.find()||c.find())return null;
  Matcher m=AMOUNT.matcher(t);if(!m.find())return null;
  BigDecimal v=new BigDecimal(m.group(1).replace(',','.'));String unit=m.group(2).equals("zl")?"PLN":m.group(2).toUpperCase(Locale.ROOT);
  if(v.signum()<=0||m.find())return null;return new String[]{v.setScale(2).toPlainString(),unit};
 }
 static String answer(JSONObject a,int months){
  try{
   if(a==null||!"research".equals(a.optString("kind"))||!"price".equals(a.optString("adaptive_criterion064")))return HOLD;
   String topic=a.getString("research_topic061");if(ResearchPair062.safe(topic)==null)return HOLD;
   JSONArray urls=a.getJSONArray("sources"),rows=a.getJSONArray("read_sources");if(urls.length()<1||urls.length()>2||urls.length()!=rows.length())return HOLD;
   Map<String,Set<Integer>> values=new LinkedHashMap<>();boolean uncertain=false;
   for(int i=0;i<urls.length();i++){String u=urls.getString(i);JSONObject row=rows.getJSONObject(i);if(!u.equals(row.optString("url")))return HOLD;PublicWeb.validate(new URI(u));
    List<String> quoted=ResearchAudit059.quoted(row);if(quoted.isEmpty())return HOLD;if(row.has("price_context069")&&!Boolean.FALSE.equals(row.opt("price_context069")))return AMBIG;
    for(String q:quoted){if(!ResearchPair062.words(q).containsAll(ResearchPair062.words(topic)))return HOLD;String[] v=extract(q);if(v==null){uncertain=true;continue;}values.computeIfAbsent(v[0]+" "+v[1],k->new TreeSet<>()).add(i+1);}
   }
   if(values.isEmpty())return uncertain?AMBIG:HOLD;if(uncertain||values.size()!=1)return AMBIG;
   String key=values.keySet().iterator().next();String[] parts=key.split(" ");List<String> ids=new ArrayList<>();for(int i:values.get(key))ids.add("[S"+i+"]");
   String total=new BigDecimal(parts[0]).multiply(BigDecimal.valueOf(months)).toPlainString();
   return topic+": odczytana cena "+key+" miesięcznie ("+String.join(", ",ids)+"). Jeśli stawka pozostanie stała przez "+months+" mies., suma wyniesie "+total+" "+parts[1]+". To obliczenie z zachowanych cytatów, nie potwierdzona oferta roczna; bez przeliczania walut, dodatkowych opłat i zmian ceny.";
  }catch(Exception e){return HOLD;}
 }
}
