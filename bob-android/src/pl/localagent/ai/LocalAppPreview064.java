package pl.localagent.ai;
import java.io.*;
import java.util.*;
import org.json.*;
import android.app.*;
import android.webkit.*;
import java.nio.charset.StandardCharsets;
final class LocalAppPreview064{
 static final String HOLD="Nie potwierdziłem programu do podglądu. Utwórz kalkulator lub formularz w rozmowie; nie uruchamiam obcego ani zmienionego HTML.";
 static boolean request(String t){return Arrays.asList("pokaz jak dziala","pokaz ten program","pokaz podglad programu","otworz podglad programu","uruchom ten program").contains(NaturalChat.fold(t).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$",""));}
 static JSONObject anchor(String project,String kind,String name,String body,byte[] raw)throws Exception{return new JSONObject().put("kind","local_app064").put("project",project).put("app",kind).put("name",name).put("body",body).put("sha",ArtifactPhoto.sha(raw));}
 static byte[] verified(JSONObject a,String project,byte[] actual)throws Exception{
  if(a==null||!"local_app064".equals(a.optString("kind"))||!project.equals(a.optString("project")))throw new IOException(HOLD);
  String name=a.getString("name"),body=a.getString("body"),kind=a.getString("app");
  if(!name.matches("(?i)[A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\\.html")||body.length()<1||body.length()>220)throw new IOException(HOLD);
  byte[] raw;if(kind.equals("calculator"))raw=CalculatorApp064.build(body).raw;else if(kind.equals("form"))raw=FormApp064.build(body).raw;else throw new IOException(HOLD);
  if(!Arrays.equals(actual,raw)||!ArtifactPhoto.sha(raw).equals(a.optString("sha")))throw new IOException(HOLD);return raw;
 }
 static void display(Activity activity,byte[] raw){
  WebView view=new WebView(activity);WebSettings s=view.getSettings();s.setJavaScriptEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setAllowFileAccessFromFileURLs(false);s.setAllowUniversalAccessFromFileURLs(false);s.setBlockNetworkLoads(true);s.setDomStorageEnabled(false);s.setDatabaseEnabled(false);s.setJavaScriptCanOpenWindowsAutomatically(false);s.setSupportMultipleWindows(false);
  view.setWebViewClient(new WebViewClient(){
   @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){return true;}
   @Override public boolean shouldOverrideUrlLoading(WebView v,String url){return true;}
   @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest r){
    // The verified in-memory main document has no remote origin. Allow WebView's
    // initial about:blank/data document only; all subresources and every network
    // or file request still receive an empty response.
    if(r.isForMainFrame()&&"GET".equals(r.getMethod())&&("about:blank".equals(r.getUrl().toString())||"data".equals(r.getUrl().getScheme())))return new WebResourceResponse("text/html","utf-8",new ByteArrayInputStream(raw));
    return new WebResourceResponse("text/plain","utf-8",new ByteArrayInputStream(new byte[0]));
   }
  });
  android.widget.LinearLayout panel=new android.widget.LinearLayout(activity);panel.addView(view,new android.widget.LinearLayout.LayoutParams(-1,(int)(420*activity.getResources().getDisplayMetrics().density)));
  AlertDialog dialog=new AlertDialog.Builder(activity).setTitle("Podgląd programu (offline)").setMessage("Tryb próbny, bez zapisu i eksportu CSV.").setView(panel).setPositiveButton("Zamknij",null).create();
  dialog.setOnDismissListener(d->{view.stopLoading();view.destroy();});dialog.show();view.loadDataWithBaseURL(null,new String(raw,StandardCharsets.UTF_8),"text/html","UTF-8",null);
 }
}
