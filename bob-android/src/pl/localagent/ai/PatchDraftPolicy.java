package pl.localagent.ai;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
final class PatchDraftPolicy {
    static String sha(String s)throws Exception{
        byte[] bytes=MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8));
        StringBuilder b=new StringBuilder();for(byte x:bytes)b.append(String.format(java.util.Locale.ROOT,"%02x",x&255));return b.toString();
    }
    static boolean digest(String s){return s!=null&&s.matches("[a-f0-9]{64}");}
    static boolean valid(String project,String path,String old,String next,String content)throws Exception{
        return digest(project)&&path!=null&&!path.isEmpty()&&digest(old)&&digest(next)&&content!=null&&content.getBytes(StandardCharsets.UTF_8).length>0&&content.getBytes(StandardCharsets.UTF_8).length<=80000&&next.equals(sha(content));
    }
    static boolean canRestore(String project,String selected,String old,String actual,boolean conflict){
        return digest(project)&&project.equals(selected)&&digest(old)&&old.equals(actual)&&!conflict;
    }
}
