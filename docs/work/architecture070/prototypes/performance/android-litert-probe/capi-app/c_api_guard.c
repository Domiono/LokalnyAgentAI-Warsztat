/* Native C API no-model validation against exact vendor 1.2.0 headers. */
#include "engine.h"
#include <stddef.h>
#if LITERT_LM_C_API_VERSION_MAJOR != 1 || LITERT_LM_C_API_VERSION_MINOR != 2 || LITERT_LM_C_API_VERSION_PATCH != 0
#error "Unexpected vendor header version"
#endif
int bob_capi_no_model_guard(void) {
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
    return 0;
}
