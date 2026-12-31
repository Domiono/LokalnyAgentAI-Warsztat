package pl.localagent.ai;
import java.util.Locale;
/** Negative prefilter for ASCII sources. Non-ASCII takes exact old line path. */
final class SearchText069 {
 static boolean mayMatch(String body,String foldedQuery){
  for(int i=0;i<body.length();i++)if(body.charAt(i)>127)return true;
  return body.toLowerCase(Locale.ROOT).contains(foldedQuery);
 }
}
