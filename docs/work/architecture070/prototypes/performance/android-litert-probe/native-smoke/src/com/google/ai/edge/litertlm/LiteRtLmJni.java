package com.google.ai.edge.litertlm;
/**
 * Test-only one-method declaration of the exact exported official JNI ABI.
 * Not a replacement for the vendor Kotlin class and not part of Bob.
 */
public final class LiteRtLmJni {
    static { System.loadLibrary("litertlm_jni"); }
    public native void nativeSetMinLogSeverity(int severity);
}
