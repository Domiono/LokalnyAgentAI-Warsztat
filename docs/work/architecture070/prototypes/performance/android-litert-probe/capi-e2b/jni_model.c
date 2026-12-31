#include <jni.h>
#include <stdlib.h>
#include <string.h>
#include "model_core.h"
/* Explicit UTF-8 bytes instead of JNI modified UTF-8. Bounded and no embedded NUL. */
static char *bytes(JNIEnv *env,jbyteArray a) {
    if(!a)return NULL;
    jsize n=(*env)->GetArrayLength(env,a);
    if(n<=0||n>65536)return NULL;
    char *p=malloc((size_t)n+1);if(!p)return NULL;
    (*env)->GetByteArrayRegion(env,a,0,n,(jbyte*)p);
    if((*env)->ExceptionCheck(env)||memchr(p,0,(size_t)n)){free(p);return NULL;}
    p[n]=0;return p;
}
static jbyteArray result(JNIEnv *env,char *p){
    if(!p)return NULL;
    size_t n=strlen(p);if(n>65536){free(p);return NULL;}
    jbyteArray a=(*env)->NewByteArray(env,(jsize)n);
    if(a)(*env)->SetByteArrayRegion(env,a,0,(jsize)n,(const jbyte*)p);
    free(p);return a;
}
JNIEXPORT jint JNICALL Java_pl_bob_capie2b_NativeModel_open
(JNIEnv *env,jclass type,jbyteArray model,jbyteArray cache){
    (void)type;char *m=bytes(env,model),*c=bytes(env,cache);
    int rc=m&&c?bob_open(m,c):99;free(m);free(c);return rc;
}
JNIEXPORT jbyteArray JNICALL Java_pl_bob_capie2b_NativeModel_ask
(JNIEnv *env,jclass type,jbyteArray sys,jbyteArray user,jbyteArray schema){
    (void)type;char *s=bytes(env,sys),*u=bytes(env,user),*v=bytes(env,schema);
    char *r=s&&u&&(!schema||v)?bob_ask(s,u,v):NULL;free(s);free(u);free(v);return result(env,r);
}
JNIEXPORT jbyteArray JNICALL Java_pl_bob_capie2b_NativeModel_cancelProbe
(JNIEnv *env,jclass type,jbyteArray sys,jbyteArray user){
    (void)type;char *s=bytes(env,sys),*u=bytes(env,user);
    char *r=s&&u?bob_cancel_probe(s,u):NULL;free(s);free(u);return result(env,r);
}
JNIEXPORT jint JNICALL Java_pl_bob_capie2b_NativeModel_error
(JNIEnv *env,jclass type){(void)env;(void)type;return bob_last_error();}
JNIEXPORT void JNICALL Java_pl_bob_capie2b_NativeModel_close
(JNIEnv *env,jclass type){(void)env;(void)type;bob_close();}
