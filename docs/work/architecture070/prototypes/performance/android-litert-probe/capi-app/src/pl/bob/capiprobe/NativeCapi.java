package pl.bob.capiprobe;
/** Minimal owned shim. Not the Java25 vendor class. */
public final class NativeCapi {
    static { System.loadLibrary("bob_capi_probe"); }
    public static native int nativeNoModelGuard();
}
