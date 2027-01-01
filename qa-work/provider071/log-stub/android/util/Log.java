package android.util;
/** QA JVM log sink only, never included in Android APK. */
public final class Log { public static final java.util.List<String> records=new java.util.ArrayList<>(); public static int i(String tag,String message){records.add(tag+" "+message);return 0;} }
