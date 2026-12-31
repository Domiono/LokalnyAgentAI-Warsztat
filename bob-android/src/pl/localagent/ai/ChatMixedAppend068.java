package pl.localagent.ai;
import java.util.function.IntFunction;
import java.util.function.Predicate;
/** Reuse stable media rows only when appending plain text; dropping a media
 * row needs full render to release its tracked/deferred image callbacks. */
final class ChatMixedAppend068{
 static int plan(Object rendered,Object previous,int before,int after,int children,
                IntFunction<Object> beforeRow,IntFunction<Object> afterRow,
                Predicate<Object> plain,Predicate<Object> stable){
  if(after<1||!plain.test(afterRow.apply(after-1)))return ChatAppendReuse065.FALLBACK;
  int drop=ChatAppendReuse065.plan(rendered,previous,before,after,children,beforeRow,afterRow,stable);
  if(drop>0&&!plain.test(beforeRow.apply(before-Math.min(ChatAppendReuse065.VISIBLE,before))))return ChatAppendReuse065.FALLBACK;
  return drop;
 }
}
