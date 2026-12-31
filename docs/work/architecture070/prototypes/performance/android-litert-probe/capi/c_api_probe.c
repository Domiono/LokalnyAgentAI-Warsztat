/* Compile-only feasibility probe against official v0.21.0 public headers.
 * Candidate future on-device JNI function body; never runs inference or loads a model.
 * Runtime archive was inspected statically; this source was not linked or executed.
 */
#include "engine.h"
#include <stdio.h>
#include <unistd.h>
#if LITERT_LM_C_API_VERSION_MAJOR != 1 || LITERT_LM_C_API_VERSION_MINOR != 2 || LITERT_LM_C_API_VERSION_PATCH != 0
#error "Unexpected vendor header version"
#endif
int main(void) {
    int major=0, minor=0, patch=0;
    LiteRtLmStatusCode rc=litert_lm_get_api_version(&major,&minor,&patch);
    if (rc!=kLiteRtLmStatusOk || major!=1 || minor!=2 || patch!=0) return 1;
    rc=litert_lm_get_api_version(NULL,&minor,&patch);
    if (rc!=kLiteRtLmStatusInvalidArgument) return 2;
    LiteRtLmEngineSettings *settings=NULL;
    rc=litert_lm_engine_settings_create(NULL,"cpu",NULL,NULL,&settings);
    if (rc!=kLiteRtLmStatusInvalidArgument || settings!=NULL) return 3;
    LiteRtLmEngine *engine=NULL;
    rc=litert_lm_engine_create(NULL,&engine);
    if (rc!=kLiteRtLmStatusInvalidArgument || engine!=NULL) return 4;
    #if defined(__aarch64__)
    const char *abi="arm64-v8a";
#elif defined(__x86_64__)
    const char *abi="x86_64";
#else
#error "Unsupported ABI"
#endif
    printf("C_API_NO_MODEL_VERSION_AND_NULL_GUARDS_PASS version=%d.%d.%d pid=%d abi=%s model_loaded=false\n",major,minor,patch,(int)getpid(),abi);
    return 0;
}
