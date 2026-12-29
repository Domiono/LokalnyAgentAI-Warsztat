package pl.localagent.ai;
/** Pure local classification of bounded, known artifact metadata. */
final class RemoteResultPolicy {
    static final int MAX_ATTEMPTS=6,MAX_ZIP=8*1024*1024;
    static String kind(String name,boolean expired,long size,String id){
        if(expired||size<=0||size>MAX_ZIP||id==null||!id.matches("[1-9][0-9]{0,20}"))return null;
        if("ai-image".equals(name)||"realistic-image".equals(name))return "photo";
        if("blender-model".equals(name))return "model";
        return null;
    }
    static String decide(int rows,int valid,String kind){return rows==0?"retry":valid==1?kind:"fallback";}
    static int nextAttempt(int attempts){return Math.min(MAX_ATTEMPTS,Math.max(0,attempts)+1);}
    static boolean exhausted(int attempts){return attempts>=MAX_ATTEMPTS;}
}
