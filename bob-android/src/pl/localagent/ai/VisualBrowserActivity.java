package pl.localagent.ai;
import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.text.InputType;
import android.view.View;
import android.webkit.*;
import android.widget.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
/** Separate visual browser process. No native JS interface, no session credentials. */
public final class VisualBrowserActivity extends Activity {
 private static boolean webViewConfigured=false;
 private volatile WebView web;private FrameLayout renderHost;private EditText input;private TextView status;private Button toBob,back,forward,external;private String current,lastAttempted;private volatile boolean closed=false;private boolean loading=false;
 private final VisualHandoff076.Navigation handoff076=new VisualHandoff076.Navigation();
 private final ExecutorService navigation=Executors.newSingleThreadExecutor();private final Semaphore resources=new Semaphore(4);private final VisualHistory history=new VisualHistory();
 @Override public void onCreate(Bundle b){super.onCreate(b);String returnTicket=getIntent().getStringExtra(VisualHandoff076.EXTRA);if(returnTicket!=null)setResult(RESULT_CANCELED,new Intent().putExtra(VisualHandoff076.EXTRA,returnTicket));if(!webViewConfigured){WebView.setDataDirectorySuffix("bob_visual_public");webViewConfigured=true;}getWindow().setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
  LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setBackgroundColor(Color.rgb(20,21,24));root.setPadding(dp(8),dp(8),dp(8),dp(8));setContentView(root);
  if(android.os.Build.VERSION.SDK_INT>=30){getWindow().setDecorFitsSystemWindows(false);root.setOnApplyWindowInsetsListener((v,i)->{android.graphics.Insets a=i.getInsets(android.view.WindowInsets.Type.systemBars()|android.view.WindowInsets.Type.displayCutout());android.graphics.Insets ime=i.getInsets(android.view.WindowInsets.Type.ime());v.setPadding(a.left+dp(8),a.top+dp(8),a.right+dp(8),Math.max(a.bottom,ime.bottom)+dp(8));return i;});root.requestApplyInsets();}
  LinearLayout row=new LinearLayout(this);root.addView(row);back=button("◀",v->back());back.setMinimumWidth(0);row.addView(back,new LinearLayout.LayoutParams(dp(42),dp(48)));forward=button("▶",v->forward());forward.setMinimumWidth(0);row.addView(forward,new LinearLayout.LayoutParams(dp(42),dp(48)));input=new EditText(this);input.setSingleLine(true);input.setTextColor(Color.WHITE);input.setHintTextColor(Color.LTGRAY);input.setHint("Adres lub wyszukiwanie");input.setInputType(InputType.TYPE_CLASS_TEXT|InputType.TYPE_TEXT_VARIATION_URI);row.addView(input,new LinearLayout.LayoutParams(0,dp(48),1));Button go=button("Idź",v->requestInput());go.setMinimumWidth(0);row.addView(go,new LinearLayout.LayoutParams(dp(58),dp(48)));input.setImeOptions(android.view.inputmethod.EditorInfo.IME_ACTION_GO);input.setOnEditorActionListener((v,id,e)->{if(id==android.view.inputmethod.EditorInfo.IME_ACTION_GO){requestInput();return true;}return false;});
  LinearLayout actions=new LinearLayout(this);root.addView(actions);toBob=button("Do Boba",v->{String ticket=getIntent().getStringExtra(VisualHandoff076.EXTRA);if(!loading&&handoff076.canReturn(current)&&ticket!=null){setResult(RESULT_OK,new Intent().setData(Uri.parse(current)).putExtra(VisualHandoff076.EXTRA,ticket));handoff076.close();finish();}});actions.addView(toBob,new LinearLayout.LayoutParams(0,-2,1));actions.addView(button("Odśwież",v->{if(lastAttempted!=null)navigate(lastAttempted,lastAttempted.equals(current)?VisualHistory.Mode.RELOAD:VisualHistory.Mode.NEW);}),new LinearLayout.LayoutParams(0,-2,1));external=button("Zewnętrzna",v->{if(!loading&&handoff076.canView(current))try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(current)));}catch(Exception e){setStatus("Brak zewnętrznej przeglądarki.");}});actions.addView(external,new LinearLayout.LayoutParams(0,-2,1));
  status=new TextView(this);status.setTextColor(Color.rgb(166,198,189));status.setTextSize(13);status.setPadding(dp(5),dp(3),dp(5),dp(4));root.addView(status);
  renderHost=new FrameLayout(this);renderHost.setBackgroundColor(Color.WHITE);root.addView(renderHost,new LinearLayout.LayoutParams(-1,0,1));
  setStatus("Publiczny podgląd wizualny. Bez logowania i JavaScript; część witryn może działać w ograniczonym trybie.");refresh();String start=getIntent().getStringExtra("address");if(start!=null&&!start.isEmpty()){input.setText(start);requestInput();}
 }
 private boolean rendererOwns(WebView view,long attempt,VisualPageCache cache){return !closed&&view==web&&handoff076.active(attempt,cache.url);}
 private void retireRenderer(){WebView old=web;web=null;if(old!=null){old.stopLoading();renderHost.removeView(old);old.destroy();}}
 private void renderDocument(long attempt,VisualPageCache cache,VisualWebPolicy.Budget captured,VisualHistory.Mode mode){
  if(closed||!handoff076.active(attempt,cache.url))return;
  retireRenderer();
  WebView v=new WebView(this);v.setBackgroundColor(Color.WHITE);web=v;
  WebSettings s=v.getSettings();
  s.setJavaScriptEnabled(false);s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setAllowFileAccessFromFileURLs(false);s.setAllowUniversalAccessFromFileURLs(false);s.setDomStorageEnabled(false);s.setDatabaseEnabled(false);s.setGeolocationEnabled(false);s.setSaveFormData(false);s.setSupportMultipleWindows(false);s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);s.setCacheMode(WebSettings.LOAD_NO_CACHE);s.setSafeBrowsingEnabled(true);s.setBuiltInZoomControls(true);s.setDisplayZoomControls(false);s.setLoadWithOverviewMode(true);s.setUseWideViewPort(true);
  CookieManager.getInstance().setAcceptCookie(false);CookieManager.getInstance().setAcceptThirdPartyCookies(v,false);v.setDownloadListener((u,a,c,m,n)->{if(rendererOwns(v,attempt,cache))setStatus("Pobieranie wyłączone w podglądzie publicznym. Użyj zewnętrznej przeglądarki.");});

  v.setWebViewClient(new WebViewClient(){
   @Override public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){if(!rendererOwns(w,attempt,cache)||!r.isForMainFrame()||!r.hasGesture()||!"GET".equals(r.getMethod()))return true;try{navigate(VisualWebPolicy.validate(r.getUrl().toString()).toString(),VisualHistory.Mode.NEW);}catch(Exception e){if(!loading){handoff076.close();refresh();}setStatus(e.getMessage());}return true;}
   @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){
    if(!rendererOwns(w,attempt,cache)||!"GET".equals(r.getMethod()))return blocked();String u=r.getUrl().toString();if(!u.startsWith("https://"))return blocked();
    if(r.isForMainFrame()){byte[] main=cache.forMainRequest(u,true,r.getMethod());return main==null||!rendererOwns(w,attempt,cache)||!handoff076.served(attempt,cache.url)?blocked():response("text/html",main);}
    try{if(!resources.tryAcquire(8,TimeUnit.SECONDS))return blocked();}catch(InterruptedException e){Thread.currentThread().interrupt();return blocked();}
    try{if(!rendererOwns(w,attempt,cache))return blocked();VisualWebFetch.Result result=VisualWebFetch.get(u,captured,false);return rendererOwns(w,attempt,cache)?response(result.mime,result.bytes):blocked();}catch(Exception e){return blocked();}finally{resources.release();}
   }
   @Override public void onPageFinished(WebView w,String url){
    if(!rendererOwns(w,attempt,cache)||!loading||!cache.url.equals(url))return;
    loading=false;if(handoff076.displayed(attempt,url)){history.commit(url,mode);current=url;lastAttempted=url;input.setText(url);refresh();setStatus("Publiczny podgląd: "+current+". Skrypty i logowanie wyłączone. "+(handoff076.canReturn(current)?"Do Boba przekazuje adres do nowego odczytu.":"Wybierz publiczną stronę wynikową bez parametrów adresu."));}
    else{handoff076.fail(attempt);refresh();setStatus("Nie potwierdzono wyświetlenia strony. Otwórz ją jawnie ponownie.");}
   }
   @Override public void onReceivedError(WebView w,WebResourceRequest r,WebResourceError e){if(r.isForMainFrame()&&rendererOwns(w,attempt,cache))renderFailure(attempt,r.getUrl().toString(),String.valueOf(e.getDescription()));}
   @Override public void onReceivedHttpError(WebView w,WebResourceRequest r,WebResourceResponse e){if(r.isForMainFrame()&&rendererOwns(w,attempt,cache))renderFailure(attempt,r.getUrl().toString(),"HTTP "+e.getStatusCode());}
   @Override public void onReceivedSslError(WebView w,SslErrorHandler h,android.net.http.SslError e){h.cancel();if(rendererOwns(w,attempt,cache))renderFailure(attempt,e.getUrl(),"Błąd certyfikatu HTTPS.");}
  });
  renderHost.addView(v,new FrameLayout.LayoutParams(-1,-1));v.loadUrl(cache.url);
 }
 private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
 private Button button(String t,View.OnClickListener fn){Button b=new Button(this);b.setText(t);b.setAllCaps(false);b.setOnClickListener(fn);return b;}
 private static WebResourceResponse response(String mime,byte[] content){Map<String,String> h=new HashMap<>();h.put("Cache-Control","no-store");h.put("Content-Security-Policy",VisualWebPolicy.CSP);h.put("X-Content-Type-Options","nosniff");return new WebResourceResponse(mime,mime.startsWith("text/")?"UTF-8":null,200,"OK",h,new ByteArrayInputStream(content));}
 private void renderFailure(long attempt,String url,String detail){if(!handoff076.renderFailed(attempt,url))return;loading=false;refresh();setStatus("Błąd wyświetlania strony: "+detail+". Aby przekazać adres, otwórz stronę jawnie ponownie.");}
 private static WebResourceResponse blocked(){return new WebResourceResponse("text/plain","UTF-8",403,"Blocked",Collections.singletonMap("Cache-Control","no-store"),new ByteArrayInputStream(new byte[0]));}
 private void setStatus(String t){if(!closed)status.setText(t==null?"Nie potwierdzono odczytu.":t);}
 private void refresh(){toBob.setEnabled(!loading&&handoff076.canReturn(current));external.setEnabled(!loading&&handoff076.canView(current));back.setEnabled(!loading&&history.back()!=null);forward.setEnabled(!loading&&history.forward()!=null);}
 private void requestInput(){try{String url=VisualWebPolicy.input(input.getText().toString());hideKeyboard();navigate(url,VisualHistory.Mode.NEW);}catch(Exception e){if(!loading){handoff076.close();refresh();}setStatus(e.getMessage());}}
 private void navigate(String address,VisualHistory.Mode mode){if(closed||loading)return;final long attempt=handoff076.begin();lastAttempted=address;loading=true;refresh();setStatus("Ładuję publiczną stronę…");VisualWebPolicy.Budget nextBudget=new VisualWebPolicy.Budget();navigation.submit(()->{try{VisualWebFetch.Result v=VisualWebFetch.get(address,nextBudget,true);String body=new String(v.bytes,StandardCharsets.UTF_8);if("text/plain".equals(v.mime))body="<pre>"+escape(body)+"</pre>";
   String meta="<meta http-equiv=\"Content-Security-Policy\" content=\""+VisualWebPolicy.CSP+"\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">";String html="<!doctype html>"+meta+body.replaceFirst("(?i)^\\s*<!doctype[^>]*>","");
   VisualPageCache cache=new VisualPageCache(v.url,html);
   runOnUiThread(()->{if(closed||!handoff076.fetched(attempt,cache.url))return;lastAttempted=cache.url;input.setText(cache.url);setStatus("Pobrano HTML. Wyświetlam stronę…");try{renderDocument(attempt,cache,nextBudget,mode);}catch(RuntimeException failed){renderFailure(attempt,cache.url,"Nie udało się uruchomić widoku.");}refresh();});
  }catch(Exception e){String m=String.valueOf(e.getMessage());runOnUiThread(()->{if(closed||!handoff076.fail(attempt))return;loading=false;refresh();setStatus("Nie udało się otworzyć: "+m+". Nie omijam ograniczeń. Aby przekazać poprzedni adres, otwórz go jawnie ponownie.");});}});}
 private static String escape(String v){return v.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;");}
 private void hideKeyboard(){((android.view.inputmethod.InputMethodManager)getSystemService(INPUT_METHOD_SERVICE)).hideSoftInputFromWindow(input.getWindowToken(),0);input.clearFocus();if(web!=null)web.requestFocus();}
 private void back(){String target=history.back();if(!loading&&target!=null){hideKeyboard();navigate(target,VisualHistory.Mode.BACK);}}
 private void forward(){String target=history.forward();if(!loading&&target!=null){hideKeyboard();navigate(target,VisualHistory.Mode.FORWARD);}}
 @Override public void onBackPressed(){if(!loading&&history.back()!=null)back();else super.onBackPressed();}
 @Override protected void onDestroy(){closed=true;handoff076.close();navigation.shutdownNow();retireRenderer();super.onDestroy();}
}
