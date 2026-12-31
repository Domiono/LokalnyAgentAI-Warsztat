
package pl.localagent.ai;
import java.util.*;
import java.util.function.BooleanSupplier;
/** Host-only pilot, no registry tool, model route or default change. */
final class AndroidDirectCapture070 {
 static PublicCaptureBridge070.Result run(boolean enabled,PublicCaptureBridge070.Goal goal,PublicCaptureBridge070.Permit permit,String scope,long generation,byte[] key,long now,BooleanSupplier current)throws Exception{
  if(!enabled)return null;
  return PublicCaptureBridge070.run(true,goal,permit,scope,generation,key,now,current,url->{
   final List<PublicCaptureBridge070.Observation> captured=new ArrayList<>(1);
   PublicWeb.Page page=PublicWeb.readPage(url,(actual,raw,type,parsed)->{
    PublicCaptureBridge070.require(url.equals(actual)&&url.equals(parsed.url)&&captured.isEmpty());
    captured.add(new PublicCaptureBridge070.Observation(actual,type,raw,parsed.documentRows));
   });
   PublicCaptureBridge070.require(url.equals(page.url)&&captured.size()==1);
   return captured.get(0);
  });
 }
}
