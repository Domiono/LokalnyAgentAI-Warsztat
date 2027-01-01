package pl.localagent.ai;
import java.math.BigDecimal;import java.util.*;import org.json.*;
/** Isolated historical two-capture comparison. Owner must validate source HMAC and scope. No network. */
final class BrowserRevision071 {
 static final String KIND="browser_same_url_revision071_HOLD",PURPOSE="browser_same_url_revision071";
 static void req(boolean b){NativeBrowserReview070.req(b);}
 static JSONObject meta(JSONObject r)throws Exception{JSONObject b=r.getJSONObject("body"),s=b.getJSONArray("sources").getJSONObject(0);return new JSONObject().put("url",s.getString("url")).put("receipt_id",GoalContract068.digest(r)).put("captured_ms",b.getLong("captured_ms")).put("raw_sha",s.getString("raw_sha")).put("row_count",s.getJSONArray("rows").length()).put("bounded_capture",true);}
 static void safe(String s,int max)throws Exception{req(s!=null&&s.codePointCount(0,s.length())<=max&&!PersonalMemory.sensitive(s)&&ProjectReadPolicy.scrub(s).equals(s)&&!GoalPublicResearch068.VETO.matcher(ResearchPolicy.fold(s)).find());for(int i=0;i<s.length();i++)req(s.charAt(i)>=32);}
 static JSONObject record(PublicCaptureBridge070.Goal g)throws Exception{
  req(g.accepted&&g.urls.size()==1&&g.criteria.size()>=1&&g.criteria.size()<=3);safe(g.question,200);req(!g.question.trim().isEmpty());PublicWeb.validate(new java.net.URI(g.urls.get(0)));JSONArray cs=new JSONArray();Set<String> ids=new HashSet<>();
  for(PublicCaptureBridge070.Criterion c:g.criteria){req(c.id.matches("[A-Za-z][A-Za-z0-9_-]{0,47}")&&ids.add(c.id));boolean literal=c.kind.equals("literal");req(literal||c.kind.equals("measure"));req(c.text.size()==(literal?1:3));for(String x:c.text){req(x!=null&&x.codePointCount(0,x.length())<=300);safe(x,300);}req(literal?!c.text.get(0).trim().isEmpty():!c.text.get(1).trim().isEmpty()&&(!c.text.get(0).trim().isEmpty()||!c.text.get(2).trim().isEmpty()));cs.put(new JSONObject().put("id",c.id).put("kind",c.kind).put("text",new JSONArray(c.text)));}
  return new JSONObject().put("scope",g.scope).put("question_sha",GoalContract068.digest(g.question)).put("topic_sha",GoalContract068.digest(g.topic)).put("criteria",cs).put("urls",new JSONArray(g.urls));
 }
 static final class Match{final JSONObject evidence;final BigDecimal value;final boolean ambiguous;Match(JSONObject e,BigDecimal v,boolean a){evidence=e;value=v;ambiguous=a;}}
 static List<Match> matches(JSONObject receipt,PublicCaptureBridge070.Criterion c)throws Exception{
  JSONObject b=receipt.getJSONObject("body"),s=b.getJSONArray("sources").getJSONObject(0);JSONArray rows=s.getJSONArray("rows");List<Match> out=new ArrayList<>();String id=GoalContract068.digest(receipt);
  for(int j=0;j<rows.length();j++){ResearchStop059.check();String row=rows.getString(j);int start=0,end=row.codePointCount(0,row.length());BigDecimal value=null;boolean multiple=false;
   if(c.kind.equals("literal")){String phrase=c.text.get(0);int p=row.indexOf(phrase);if(p<0)continue;start=row.codePointCount(0,p);end=start+phrase.codePointCount(0,phrase.length());multiple=row.indexOf(phrase,p+phrase.length())>=0;}
   else{Object[] m=PublicCaptureBridge070.measure(row);if(m==null||!c.text.equals(m[0]))continue;value=(BigDecimal)m[1];}
   out.add(new Match(new JSONObject().put("url",s.getString("url")).put("ref",PublicCaptureBridge070.span(receipt,j,start,end)).put("context",row).put("receipt_id",id).put("captured_ms",b.getLong("captured_ms")),value,multiple));
  }return out;
 }
 static JSONArray evidence(List<Match> rows){JSONArray a=new JSONArray();for(int i=0;i<Math.min(3,rows.size());i++)a.put(rows.get(i).evidence);return a;}
 static JSONArray compare(PublicCaptureBridge070.Goal g,JSONObject old,JSONObject fresh)throws Exception{
  JSONArray values=new JSONArray();for(PublicCaptureBridge070.Criterion c:g.criteria){List<Match> a=matches(old,c),b=matches(fresh,c);boolean ambiguous=a.size()>1||b.size()>1||a.stream().anyMatch(x->x.ambiguous)||b.stream().anyMatch(x->x.ambiguous);String state=ambiguous?"ambiguous_observation":a.isEmpty()&&b.isEmpty()?"neither_observed":a.isEmpty()?"before_not_observed":b.isEmpty()?"after_not_observed":c.kind.equals("literal")?"literal_in_both":a.get(0).value.compareTo(b.get(0).value)==0?"observed_measure_same":"observed_measure_changed";
   values.put(new JSONObject().put("id",c.id).put("state",state).put("before",evidence(a)).put("after",evidence(b)).put("before_count",a.size()).put("after_count",b.size()));
  }return values;
 }
 static JSONObject result(String sha,PublicCaptureBridge070.Goal g,JSONObject old,JSONObject fresh)throws Exception{JSONObject a=meta(old),b=meta(fresh);return new JSONObject().put("kind",KIND).put("plan_sha",sha).put("before",a).put("after",b).put("same_body_bytes",a.getString("raw_sha").equals(b.getString("raw_sha"))).put("criteria",compare(g,old,fresh)).put("network_attempted",false).put("truth_verified",false).put("complete_page_verified",false).put("independent_sources_confirmed",false).put("observation_scope","two_bounded_captures_same_exact_url");}
}
