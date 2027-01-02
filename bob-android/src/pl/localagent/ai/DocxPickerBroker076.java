package pl.localagent.ai;
import android.app.Activity;
import android.content.*;
import android.net.Uri;
import android.os.Bundle;
/** Nonexported, same-UID broker. Correlates opaque host nonce with a single
 * system picker result; never reads a document or persists a grant. */
public final class DocxPickerBroker076 extends Activity {
 static final String TOKEN="pl.localagent.ai.docx076.PICKER_TOKEN";static final int HOST_REQUEST=118;private static final int PICK=1;
 private String token;private boolean finished;
 @Override public void onCreate(Bundle state){
  super.onCreate(state);token=getIntent()==null?null:getIntent().getStringExtra(TOKEN);
  if(token==null||!token.matches("[a-f0-9]{64}")||state!=null){reply(RESULT_CANCELED,null);return;}
  try{startActivityForResult(AndroidDocxSaf076.pickerIntent(),PICK);}catch(RuntimeException e){reply(RESULT_CANCELED,null);}
 }
 @Override protected void onActivityResult(int request,int result,Intent data){
  super.onActivityResult(request,result,data);
  if(request!=PICK||finished)return;
  Uri uri=result==RESULT_OK&&data!=null?data.getData():null;
  if(uri==null||!AndroidDocxSaf076.exactUri(uri)||(data.getFlags()&Intent.FLAG_GRANT_READ_URI_PERMISSION)==0){reply(RESULT_CANCELED,null);return;}
  ClipData clips=data.getClipData();
  if(clips!=null&&(clips.getItemCount()!=1||!uri.equals(clips.getItemAt(0).getUri())||clips.getItemAt(0).getIntent()!=null||clips.getItemAt(0).getText()!=null)){reply(RESULT_CANCELED,null);return;}
  reply(RESULT_OK,uri);
 }
 private void reply(int result,Uri uri){
  if(finished)return;finished=true;Intent out=new Intent();
  if(token!=null)out.putExtra(TOKEN,token);
  if(result==RESULT_OK&&uri!=null){out.setData(uri);out.setClipData(ClipData.newRawUri("DOCX",uri));out.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);}
  setResult(result,out);finish();
 }
}
