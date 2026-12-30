package pl.localagent.ai;
/** Release only an idle engine, not active inference or remote task state. */
final class IdleRelease051 {
 static final long BACKGROUND_GRACE_MS=30_000L;
 static boolean shouldRelease(boolean busy,boolean running,boolean coding,boolean hidden,long hiddenFor,boolean critical){
  return !busy&&running&&!coding&&(critical||(hidden&&hiddenFor>=BACKGROUND_GRACE_MS));
 }
}
