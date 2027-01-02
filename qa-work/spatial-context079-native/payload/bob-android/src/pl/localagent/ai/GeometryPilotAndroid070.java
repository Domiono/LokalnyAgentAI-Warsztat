package pl.localagent.ai;
import android.app.*;
import android.content.*;
import android.net.Uri;
import android.os.*;
import java.io.*;
import java.security.SecureRandom;
import java.util.Objects;
/** UI-only controller. Feature is default OFF in MainActivity preference. No general tool registration. */
final class GeometryPilotAndroid070 {
 static boolean exportRequest(int code){return GeometrySafTickets070.matches(code);}
 interface Host{
  Activity activity();String scope()throws Exception;boolean validForeground();boolean claim(boolean cancellable);void release();void worker(Runnable run);
  void releaseOwnedText()throws Exception;boolean ownedTextIdle();int nextSafCode()throws IOException;void status(String s);void acceptedDraft();
 }
 private final Host host;private final GeometryReviewState070 state;private final Handler main=new Handler(Looper.getMainLooper());
 private long epoch,formSerial,claimEpoch=-1;private boolean claimed;private OfflineGeometryHost070 running;private final GeometrySafTickets070 picker;
 GeometryPilotAndroid070(Host h)throws Exception{host=h;picker=new GeometrySafTickets070(h::nextSafCode);byte[] key=new byte[32];new SecureRandom().nextBytes(key);state=new GeometryReviewState070(true,key,()->SystemClock.elapsedRealtime());}
 private void need(boolean b)throws IOException{if(!b)throw new IOException(GeometryReviewState070.HOLD);}
 private boolean current(long e,String s){try{return epoch==e&&host.validForeground()&&Objects.equals(s,host.scope());}catch(Exception x){return false;}}
 private void done(long owner){if(claimed&&claimEpoch==owner){claimed=false;claimEpoch=-1;host.release();}}
 private void notice(long owner){if(epoch==owner)host.status(GeometryReviewState070.HOLD);}
 private void discardOwned(String token,String scope,long owner){if(epoch!=owner)return;try{state.discard(token,scope,true);}catch(Exception ignored){}}
 void open(){if(!host.validForeground()||claimed||picker.pending())return;long serial=++formSerial;GeometryVisualForm070.show(host.activity(),plan->draft(plan,serial));}
 private void draft(GeometryTypedPlan070 plan,long serial){
  if(formSerial!=serial||claimed||picker.pending()||!host.validForeground())return;
  try{String scope=host.scope();GeometryReviewState070.Draft d=state.offer(plan,scope,true);long e=++epoch;host.acceptedDraft();final boolean[] accepted={false};
   AlertDialog dialog=new AlertDialog.Builder(host.activity()).setTitle("Uruchomić lokalne modelowanie?").setMessage(d.text+"\nModel tekstowy może zostać zwolniony. Bez internetu i zapisu w projekcie.").setNegativeButton("Anuluj",null).setPositiveButton("Uruchom lokalnie",(x,y)->{if(!accepted[0]){accepted[0]=true;start(d,scope,e);}}).create();
   dialog.setOnDismissListener(x->{if(!accepted[0]&&current(e,scope)){try{state.discard(d.token,scope,true);}catch(Exception ignored){}}});dialog.show();
  }catch(Exception x){host.status(GeometryReviewState070.HOLD);}
 }
 void openSpatial(SpatialContext079 context){
  String goal=context.goal;
  if(!host.validForeground()||claimed||picker.pending())return;
  try{String scope=host.scope();long owner=epoch,serial=++formSerial;java.util.function.BooleanSupplier live=()->formSerial==serial&&!claimed&&!picker.pending()&&current(owner,scope);
   SpatialAssemblyVisual075.show(host.activity(),goal,context.label,scope,live,proposal->{if(!live.getAsBoolean())return;try{GeometryAssemblyTyped071 plan=proposal.reviewed(goal,scope,true);if(!live.getAsBoolean())return;GeometryReviewState070.Draft d=state.offerAssembly(plan,scope,true);showAssemblyDraft(d,scope,context.label);}catch(Exception x){host.status(GeometryReviewState070.HOLD);}});
  }catch(Exception x){host.status(GeometryReviewState070.HOLD);}
 }
 void openAssembly(){if(!host.validForeground()||claimed||picker.pending())return;long serial=++formSerial;GeometryAssemblyVisual071.show(host.activity(),plan->draftAssembly(plan,serial));}
 private void draftAssembly(GeometryAssemblyTyped071 plan,long serial){
  if(formSerial!=serial||claimed||picker.pending()||!host.validForeground())return;
  try{String scope=host.scope();GeometryReviewState070.Draft d=state.offerAssembly(plan,scope,true);showAssemblyDraft(d,scope);}catch(Exception x){host.status(GeometryReviewState070.HOLD);}
 }
 private void showAssemblyDraft(GeometryReviewState070.Draft d,String scope){showAssemblyDraft(d,scope,"");}
 private void showAssemblyDraft(GeometryReviewState070.Draft d,String scope,String context){
  long e=++epoch;host.acceptedDraft();final boolean[] accepted={false};
  AlertDialog dialog=new AlertDialog.Builder(host.activity()).setTitle("Uruchomić lokalny zestaw części?").setMessage((context.isEmpty()?"":context+"\n")+d.text+"\nCzęści sprawdzę kolejno. Model tekstowy może zostać zwolniony. Bez internetu i zapisu w projekcie.").setNegativeButton("Anuluj",null).setPositiveButton("Uruchom lokalnie",(x,y)->{if(!accepted[0]){accepted[0]=true;startAssembly(d,scope,e);}}).create();
  dialog.setOnDismissListener(x->{if(!accepted[0]&&current(e,scope))discardOwned(d.token,scope,e);});dialog.show();
 }
 private void startAssembly(GeometryReviewState070.Draft d,String scope,long e){
  if(!current(e,scope))return;if(!host.claim(true)){discardOwned(d.token,scope,e);notice(e);return;}claimed=true;claimEpoch=e;host.status("Przygotowuję lokalny zestaw części…");
  try{host.worker(()->{
   byte[] shell=null,worker=null;boolean ok=false;try{host.releaseOwnedText();if(host.ownedTextIdle()){shell=asset("shell.html",8192);worker=asset("geometry-worker.mjs",1000000);ok=true;}}catch(Exception ignored){}
   final byte[] a=shell,b=worker;final boolean ready=ok;main.post(()->{
    GeometryAssemblyWork071 work=null;try{need(ready&&current(e,scope)&&host.ownedTextIdle());work=state.selectAssembly(d.token,scope,true,true);nextAssembly(work,scope,e,a,b);}
    catch(Exception x){discardOwned(work==null?d.token:work.token,scope,e);notice(e);done(e);}
   });
  });}catch(RuntimeException x){discardOwned(d.token,scope,e);notice(e);done(e);}
 }
 private void nextAssembly(GeometryAssemblyWork071 work,String scope,long e,byte[] shell,byte[] worker){
  try{
   need(current(e,scope)&&host.ownedTextIdle()&&state.assemblyAlive(work,scope));GeometryAssemblyWork071.PartWork part=work.next();
   if(part==null){host.status("Sprawdzam połączenia, materiały i cały model…");host.worker(()->{
    GeometryAssemblyWork071.Verified result=null;try{result=work.build();}catch(Exception ignored){}final GeometryAssemblyWork071.Verified v=result;
    main.post(()->{try{need(v!=null&&current(e,scope)&&state.assemblyAlive(work,scope));GeometryReviewState070.Review review=state.finishAssembly(work,v,scope);renderPreview(review,scope,e,true);}catch(Exception x){discardOwned(work.token,scope,e);notice(e);done(e);}});
   });return;}
   host.status("Tworzę i sprawdzam część "+part.name+" lokalnie…");
   running=OfflineGeometryHost070.start(host.activity(),true,true,true,shell,worker,part.source,part.sourceSha,new OfflineGeometryHost070.Verifier(){
    public boolean verified(byte[] r)throws Exception{return part.verify(r);}public void cancel(){part.cancel();}
   },new OfflineGeometryHost070.Completion(){
    public void held(){if(epoch==e)running=null;discardOwned(work.token,scope,e);notice(e);done(e);}
    public void result(byte[] exact){if(epoch!=e){done(e);return;}running=null;try{need(current(e,scope)&&state.assemblyAlive(work,scope));work.accept(part,exact);nextAssembly(work,scope,e,shell,worker);}catch(Exception x){discardOwned(work.token,scope,e);notice(e);done(e);}}
   });
  }catch(Exception x){discardOwned(work.token,scope,e);notice(e);done(e);}
 }
 private void reviseAssembly(GeometryReviewState070.Review review,String scope,long e){
  if(!current(e,scope)||claimed||picker.pending())return;
  try{GeometryAssemblyVisual071.revision(host.activity(),state.assemblyParts(review,scope),(name,material,pivot)->{
   if(!current(e,scope)||claimed||picker.pending())return false;
   try{GeometryReviewState070.Draft d=state.reviseAssembly(review.token,scope,name,material,pivot,true);showAssemblyDraft(d,scope);return true;}catch(Exception x){notice(e);return false;}
  },()->discardOwned(review.token,scope,e));}catch(Exception x){notice(e);}
 }
 private byte[] asset(String n,int limit)throws IOException{try(InputStream in=host.activity().getAssets().open("geometry070/"+n)){return ArtifactPhoto.readBounded(in,limit);}}
 private void start(GeometryReviewState070.Draft d,String scope,long e){
  if(!current(e,scope))return;if(!host.claim(true)){discardOwned(d.token,scope,e);notice(e);return;}claimed=true;claimEpoch=e;host.status("Przygotowuję lokalny model 3D…");
  try{host.worker(()->{
   byte[] shell=null,worker=null;boolean ok=false;
   try{host.releaseOwnedText();if(host.ownedTextIdle()){shell=asset("shell.html",8192);worker=asset("geometry-worker.mjs",1000000);ok=true;}}catch(Exception ignored){}
   final byte[] a=shell,b=worker;final boolean ready=ok;
   main.post(()->launch(d,scope,e,a,b,ready));
  });}catch(RuntimeException x){discardOwned(d.token,scope,e);notice(e);done(e);}
 }
 private void launch(GeometryReviewState070.Draft d,String scope,long e,byte[] shell,byte[] worker,boolean ready){
  GeometryReviewState070.Work selected=null;
  try{
   need(ready&&current(e,scope)&&host.ownedTextIdle());
   GeometryReviewState070.Work work=state.select(d.token,scope,true,true);selected=work;
   host.status("Tworzę i sprawdzam model 3D lokalnie…");
   running=OfflineGeometryHost070.start(host.activity(),true,true,true,shell,worker,work.source,work.sourceSha,new OfflineGeometryHost070.Verifier(){
    public boolean verified(byte[] r)throws Exception{return work.verify(r);}
    public void cancel(){work.cancel();}
   },new OfflineGeometryHost070.Completion(){
    public void held(){if(epoch==e)running=null;discardOwned(work.token,scope,e);notice(e);done(e);}
    public void result(byte[] exact){if(epoch!=e){done(e);return;}running=null;render(work,exact,scope,e);}
   });
  }catch(Exception x){discardOwned(selected==null?d.token:selected.token,scope,e);notice(e);done(e);}
 }
 private void render(GeometryReviewState070.Work work,byte[] exact,String scope,long e){
  try{
   need(current(e,scope));GeometryReviewState070.Review review=state.finish(work,exact,scope);renderPreview(review,scope,e,false);
  }catch(Exception x){discardOwned(work.token,scope,e);notice(e);done(e);}
 }
 private void renderPreview(GeometryReviewState070.Review review,String scope,long e,boolean assembly){
  try{host.worker(()->{
    byte[] png=null;String report=null;File f=null;
    try{byte[] bytes=review.previewGlb();need(GeometryReviewState070.sha(bytes).equals(review.sha));f=File.createTempFile("bob-csg-preview-", ".glb",host.activity().getCacheDir());
     try(FileOutputStream o=new FileOutputStream(f)){o.write(bytes);}
     try(FileInputStream in=new FileInputStream(f)){GlbPreview060.Result r=GlbPreview060.build(in.getChannel(),"iso",true);png=r.png;report=r.answer;}
    }catch(Exception ignored){}finally{if(f!=null)f.delete();}
    final byte[] image=png;final String detail=report;main.post(()->{
     done(e);if(!current(e,scope)){discardOwned(review.token,scope,e);return;}if(image==null||detail==null){discardOwned(review.token,scope,e);notice(e);return;}
     host.status("Model 3D zweryfikowany; możesz obejrzeć i zapisać.");
     GeometryVisualForm070.preview(host.activity(),image,detail,new GeometryVisualForm070.Save(){
      public void cancel(){if(current(e,scope)){try{state.discard(review.token,scope,true);}catch(Exception ignored){}}}
      public void save(){export(review,scope,e);}
     },assembly?()->reviseAssembly(review,scope,e):null);
    });
   });
  }catch(Exception x){discardOwned(review.token,scope,e);notice(e);done(e);}
 }
 private void export(GeometryReviewState070.Review r,String scope,long e){
  if(!current(e,scope)||picker.pending())return;
  String issued=null;int request=-1;
  try{
   issued=state.beginExport(r.token,r.sha,scope,true);request=picker.issue(issued);
   Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT);i.setType("model/gltf-binary");i.addCategory(Intent.CATEGORY_OPENABLE);i.putExtra(Intent.EXTRA_TITLE,"Bob-model-3D.glb");host.activity().startActivityForResult(i,request);
  }catch(Exception x){
   if(request>=0)picker.take(request);if(issued!=null)discardOwned(issued,scope,e);notice(e);
  }
 }
 /** Called exactly once by MainActivity dedicated SAF result branch; no auto overwrite or project writer. */
 void onResult(int request,int result,Intent data){
  String ticket=picker.take(request);if(ticket==null)return;long e=epoch;
  if(result!=Activity.RESULT_OK||data==null||data.getData()==null){cancel();return;}
  if(!host.claim(false)){try{discardOwned(ticket,host.scope(),e);}catch(Exception ignored){}notice(e);return;}claimed=true;claimEpoch=e;
  final Uri dest=data.getData();
  try{
   final byte[] bytes=state.consumeExport(ticket,host.scope(),true);
   host.worker(()->{
    boolean verified=false;
    try{if("content".equals(dest.getScheme()))verified=VerifiedSave049.writeVerified(bytes,()->host.activity().getContentResolver().openOutputStream(dest,"wt"),()->{try(InputStream i=host.activity().getContentResolver().openInputStream(dest)){if(i==null)throw new IOException("Nie odczytano.");return ArtifactPhoto.readBounded(i,6*1024*1024);}});}catch(Exception ignored){}
    final boolean ok=verified;main.post(()->{done(e);if(epoch!=e)return;host.status(ok?"Zapisano GLB i sprawdzono dokładne bajty.":"Nie potwierdziłem treści zapisu. Sprawdź wybrany plik.");});
   });
  }catch(Exception x){notice(e);done(e);}
 }
 boolean pending(){try{return host.validForeground()&&state.pending(host.scope());}catch(Exception x){return false;}}
 /** Keep pending picker token only for its explicit external SAF result. */
 void stop(){if(!picker.pending())cancel();}
 void cancel(){epoch++;formSerial++;picker.clear();state.cancel();OfflineGeometryHost070 q=running;running=null;if(q!=null)q.cancel();}
}
