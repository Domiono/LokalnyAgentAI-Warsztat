#include <jni.h>
extern int bob_capi_no_model_guard(void);
/* No paths, model handles, tool authority, credentials or filesystem input. */
JNIEXPORT jint JNICALL Java_pl_bob_capiprobe_NativeCapi_nativeNoModelGuard
(JNIEnv *env, jclass type) {
    (void)env; (void)type;
    return (jint)bob_capi_no_model_guard();
}
