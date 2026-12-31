package pl.localagent.ai;
import java.time.*;
import org.json.*;
/** Date ranking only from unambiguous declared metadata, never event timing. */
final class SourceFreshness067{
 static String day(JSONObject dates,String key,String today){
  if(!dates.has(key))return null;
  JSONObject item=dates.optJSONObject(key);if(item==null||!(item.opt("invalid") instanceof Boolean)||item.optBoolean("invalid"))return "";
  JSONArray days=item.optJSONArray("days");if(days==null||days.length()!=1||!(days.opt(0) instanceof String))return "";
  String v=days.optString(0);return v.equals(SourceDates065.day(v))&&v.compareTo(today)<=0?v:"";
 }
 static String rank(JSONObject row){return rank(row,LocalDate.now(ZoneOffset.UTC).toString());}
 static String rank(JSONObject row,String today){
  JSONObject dates=row.optJSONObject("source_dates065");if(dates==null)return "";
  String p=day(dates,"published",today),u=day(dates,"updated",today);
  if("".equals(p)||"".equals(u)||p!=null&&u!=null&&u.compareTo(p)<0)return "";
  return u!=null?u:p!=null?p:"";
 }
}
