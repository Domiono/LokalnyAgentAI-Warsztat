package pl.bob.capimodel;
public final class NativeModel {
 static {System.loadLibrary("bob_capi_model");}
 public static native int open(byte[] model, byte[] cache);
 public static native byte[] ask(byte[] system,byte[] user,byte[] schema);
 public static native byte[] cancelProbe(byte[] system,byte[] user);
 public static native int error();
 public static native void close();
}
