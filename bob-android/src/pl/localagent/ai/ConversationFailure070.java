package pl.localagent.ai;
import java.io.IOException;
import java.util.regex.Pattern;
import org.json.*;
/** Ordinary local conversation failure and unbound discourse boundary. No tool authority. */
final class ConversationFailure070{
 static final String ABSENT="Nie mam teraz dostępnego modelu tekstowego. Nie wygenerowałem odpowiedzi. Włącz model rozmowy i wyślij to pytanie ponownie.";
 static final String UNAVAILABLE="Lokalny model tekstowy jest niedostępny lub nie odpowiedział. Nie wygenerowałem odpowiedzi. Sprawdź model rozmowy i spróbuj ponownie.";
 static final String INVALID="Lokalny model nie zwrócił potwierdzonej odpowiedzi tekstowej. Nie będę zgadywać jej treści. Spróbuj ponownie lub skróć polecenie.";
 static final String ORPHAN="Poprzednie zadanie nie ma zapisanej odpowiedzi. Nie potwierdzam jego wykonania.";
 static final String UNBOUND="Nie mam potwierdzonej odpowiedzi, do której mogę się odnieść. Podaj wprost temat lub tekst, który mam sprawdzić. Nie szukam go w internecie na podstawie domysłu.";
 static final String RAM="Nie wysłałem pytania do modelu: za mało wolnego RAM-u. Wybierz lżejszy model lub zamknij inne aplikacje i wyślij pytanie ponownie.";
 static class Known extends IOException{Known(String message){super(message);}Known(String message,Throwable cause){super(message,cause);}}
 static final class Unavailable extends Known{Unavailable(String m){super(m);}Unavailable(String m,Throwable c){super(m,c);}}
 static final class Invalid extends Known{Invalid(String m){super(m);}Invalid(String m,Throwable c){super(m,c);}}
 /** Only ordinary actual localhost request call site uses this classifier. */
 static Known transport(IOException e){
  String m=e.getMessage();
  if("HTTP 400".equals(m)||"HTTP 422".equals(m)||"Plik zbyt duży.".equals(m))return new Invalid(INVALID,e);
  return new Unavailable(UNAVAILABLE,e);
 }
 static String textValue(Object value,String finish)throws Invalid{
  if("length".equals(finish))throw new Invalid("Model osiągnął limit odpowiedzi i nie ukończył tekstu. Poproś o krótszą odpowiedź.");
  if(!(value instanceof String))throw new Invalid(INVALID);
  String text=((String)value).trim();
  if(text.isEmpty()||text.codePoints().allMatch(cp->Character.isWhitespace(cp)||Character.isSpaceChar(cp))||text.codePointCount(0,text.length())>8000||text.indexOf('�')>=0||!java.nio.charset.StandardCharsets.UTF_8.newEncoder().canEncode(text))throw new Invalid(INVALID);
  return text;
 }
 static String responseText(JSONObject body)throws Invalid{
  if(body==null)throw new Invalid(INVALID);
  JSONArray choices=body.optJSONArray("choices");JSONObject row=choices==null?null:choices.optJSONObject(0);
  JSONObject msg=row==null?null:row.optJSONObject("message");if(msg==null)throw new Invalid(INVALID);
  Object finish=row.opt("finish_reason");
  if(finish!=null&&finish!=JSONObject.NULL&&!(finish instanceof String))throw new Invalid(INVALID);
  return textValue(msg.opt("content"),finish instanceof String?(String)finish:"");
 }
 static boolean ordinary(String intent){return "chat".equals(intent)||"writing".equals(intent);}
 static String boundary(String role,String kind){
  if("user".equals(role))return "orphan";
  return "assistant".equals(role)&&ModelStop059.KIND.equals(kind)?"interrupted":null;
 }
 static String boundary(JSONArray h){
  if(h==null||h.length()==0)return null;JSONObject row=h.optJSONObject(h.length()-1);if(row==null)return null;JSONObject a=row.optJSONObject("anchor");
  return boundary(row.optString("role"),a==null?null:a.optString("kind"));
 }
 private static final Pattern DEICTIC=Pattern.compile("\\b(?:tego|tej|tych|temu|tym|tamt(?:o|a|e|en|ego|ej|ych|emu|ym)|tak(?:iego|iej|ich|iemu)|poprzedni(?:ego|ej|ch|a|e|y|m|emu))\\b");
 private static final Pattern BARE=Pattern.compile("\\b(?:to|ten|ta|te|tam)\\b");
 private static final Pattern EXPLETIVE=Pattern.compile("\\bco to (?:jest|sa)\\s+(?=[a-z0-9])");
 private static final Pattern LEAD=Pattern.compile("^(?:(?:a|no|to|wiec|teraz|prosze)[ ,]+){1,5}(?=\\S)");
 private static final Pattern POSSESSIVE=Pattern.compile("\\b(?:jego|jej|ich|nim|niej|nich)\\b");
 private static final Pattern ANTECEDENT=Pattern.compile("\\b[a-z0-9]+\\s+i\\s+(?:jego|jej|ich)\\b");
 static boolean unresolvedReference(String text){
  if(text==null||text.trim().isEmpty())return false;
  if(UnfulfilledGoal073.continuation(text))return true;
  if(Followup.resumePatch(text))return false;
  if(Followup.repairCheck(text)||Followup.explainPatch(text)||Followup.materialSize(text)>0||NaturalChat.writingFollowup(text,"writing"))return true;
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").trim();
  t=t.replaceAll("[\"„“«][^\"”»\\n]{1,120}[\"”»]"," jawny_temat ");
  t=EXPLETIVE.matcher(t).replaceAll("co jest ");t=LEAD.matcher(t).replaceFirst("");
  if(DEICTIC.matcher(t).find()||BARE.matcher(t).find())return true;
  String candidate=ResearchPolicy.explicitReadQuery(text);if(candidate==null||candidate.isEmpty())candidate=ResearchPolicy.query(text);
  if(candidate!=null&&!candidate.isEmpty()&&POSSESSIVE.matcher(NaturalChat.fold(candidate)).find()&&!ANTECEDENT.matcher(NaturalChat.fold(candidate)).find())return true;
  String q=PublicSearchPolicy.queryFromText(text);if(q!=null&&q.trim().isEmpty())return true;
  return (VerifyContext061.requested(text)||"read".equals(PublicWeb.intent(text))&&q==null)&&PublicWeb.domain(text)==null;
 }
}
