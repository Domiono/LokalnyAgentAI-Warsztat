/* Model-bearing experimental C API worker; serialized ownership, no tools. */
#define _POSIX_C_SOURCE 200809L
#include "engine.h"
#include "conversation.h"
#include "model_core.h"
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <time.h>
#include <unistd.h>
#include <stdio.h>
static LiteRtLmEngine *engine;
static int last_error;
#define CHECK_AT(n,call) do { if ((call)!=kLiteRtLmStatusOk) {last_error=(n);goto fail;} } while(0)
int bob_last_error(void){return last_error;}
void bob_close(void){if(engine){litert_lm_engine_delete(engine);engine=NULL;}}
int bob_open(const char *model,const char *cache) {
    LiteRtLmEngineSettings *settings=NULL;
    LiteRtLmSpeculativeDecodingConfig *spec=NULL;
    int major=0,minor=0,patch=0;
    last_error=0;
    if(engine||!model||!cache)return 1;
    CHECK_AT(2,litert_lm_get_api_version(&major,&minor,&patch));
    if(major!=1||minor!=2||patch!=0){last_error=3;goto fail;}
    CHECK_AT(4,litert_lm_engine_settings_create(model,"cpu",NULL,NULL,&settings));
    CHECK_AT(5,litert_lm_engine_settings_set_max_num_tokens(settings,2048));
    CHECK_AT(6,litert_lm_engine_settings_set_num_threads(settings,4));
    CHECK_AT(7,litert_lm_engine_settings_set_cache_dir(settings,cache));
    CHECK_AT(8,litert_lm_speculative_decoding_config_create(&spec));
    CHECK_AT(9,litert_lm_speculative_decoding_config_set_mode(spec,kLiteRtLmSpeculativeDecodingModeOff));
    CHECK_AT(10,litert_lm_engine_settings_set_speculative_decoding_config(settings,spec));
    CHECK_AT(11,litert_lm_engine_settings_enable_benchmark(settings));
    CHECK_AT(12,litert_lm_engine_create(settings,&engine));
fail:
    if(spec)litert_lm_speculative_decoding_config_delete(spec);
    if(settings)litert_lm_engine_settings_delete(settings);
    if(last_error&&engine)bob_close();
    return last_error;
}
static size_t token_count(const char *s) {
    LiteRtLmTokenizeResult *r=NULL;size_t n=SIZE_MAX;
    if(litert_lm_engine_tokenize(engine,s,&r)==kLiteRtLmStatusOk&&r)
      if(litert_lm_tokenize_result_get_num_tokens(r,&n)!=kLiteRtLmStatusOk)n=SIZE_MAX;
    if(r)litert_lm_tokenize_result_delete(r);
    return n;
}
typedef struct {
    LiteRtLmSamplerParams *sampler;
    LiteRtLmSessionConfig *session;
    LiteRtLmThinkingConfig *thinking;
    LiteRtLmConversationConfig *config;
    LiteRtLmConversationOptionalArgs *args;
    LiteRtLmConversation *conv;
} Turn;
static void turn_close(Turn *t){
    if(t->conv)litert_lm_conversation_delete(t->conv);
    if(t->args)litert_lm_conversation_optional_args_delete(t->args);
    if(t->config)litert_lm_conversation_config_delete(t->config);
    if(t->thinking)litert_lm_thinking_config_delete(t->thinking);
    if(t->session)litert_lm_session_config_delete(t->session);
    if(t->sampler)litert_lm_sampler_params_delete(t->sampler);
    memset(t,0,sizeof(*t));
}
static int turn_open(Turn *t,const char *system_json,const char *user_json,const char *schema) {
    last_error=0;
    if(!engine||!system_json||!user_json){last_error=20;goto fail;}
    size_t s=token_count(system_json),u=token_count(user_json);
    /* Conservative raw JSON token count plus 512 for template/output reserve. */
    if(s>=1400||u>=1536||s+u+512>=2048){last_error=21;goto fail;}
    CHECK_AT(22,litert_lm_sampler_params_create(kLiteRtLmSamplerTypeTopK,&t->sampler));
    CHECK_AT(23,litert_lm_sampler_params_set_top_k(t->sampler,1));
    CHECK_AT(24,litert_lm_sampler_params_set_temperature(t->sampler,0));
    CHECK_AT(25,litert_lm_sampler_params_set_seed(t->sampler,69));
    CHECK_AT(26,litert_lm_session_config_create(&t->session));
    CHECK_AT(27,litert_lm_session_config_set_sampler_params(t->session,t->sampler));
    CHECK_AT(28,litert_lm_session_config_set_max_output_tokens(t->session,384));
    CHECK_AT(29,litert_lm_thinking_config_create(&t->thinking));
    CHECK_AT(30,litert_lm_thinking_config_set_enable_thinking(t->thinking,false));
    CHECK_AT(31,litert_lm_conversation_config_create(&t->config));
    CHECK_AT(32,litert_lm_conversation_config_set_session_config(t->config,t->session));
    CHECK_AT(33,litert_lm_conversation_config_set_system_message(t->config,system_json));
    CHECK_AT(34,litert_lm_conversation_config_set_thinking_config(t->config,t->thinking));
    CHECK_AT(35,litert_lm_conversation_config_set_enable_constrained_decoding(t->config,schema!=NULL));
    if(schema){
      CHECK_AT(36,litert_lm_conversation_config_set_constraint_provider(t->config,kLiteRtLmConstraintProviderTypeLlGuidance));
    }
    CHECK_AT(37,litert_lm_conversation_create(engine,t->config,&t->conv));
    CHECK_AT(38,litert_lm_conversation_optional_args_create(&t->args));
    CHECK_AT(39,litert_lm_conversation_optional_args_set_max_output_tokens(t->args,384));
    CHECK_AT(40,litert_lm_conversation_optional_args_set_thinking_config(t->args,t->thinking));
    if(schema)CHECK_AT(41,litert_lm_conversation_optional_args_set_constraint(t->args,kLiteRtLmConstraintTypeJsonSchema,schema));
fail:
    if(last_error)turn_close(t);
    return last_error;
}
char *bob_ask(const char *system_json,const char *user_json,const char *schema){
    Turn t={0};LiteRtLmJsonResponse *response=NULL;const char *raw=NULL;char *copy=NULL;
    if(turn_open(&t,system_json,user_json,schema))return NULL;
    CHECK_AT(42,litert_lm_conversation_send_message(t.conv,user_json,NULL,t.args,&response));
    CHECK_AT(43,litert_lm_json_response_get_string(response,&raw));
    if(!raw||strlen(raw)>65536){last_error=44;goto fail;}
    copy=strdup(raw);if(!copy)last_error=45;
fail:
    if(response)litert_lm_json_response_delete(response);
    turn_close(&t);
    return copy;
}
typedef struct {
    pthread_mutex_t lock;pthread_cond_t changed;
    LiteRtLmConversation *conv;
    bool requested,acked,final;
    LiteRtLmStatusCode cancel_status,final_status;
    char *first;
} Cancel;
static void canceled_chunk(void *opaque,const LiteRtLmStreamChunk *chunk) {
    Cancel *c=opaque;bool final=false;const char *text=NULL;LiteRtLmStatusCode status=kLiteRtLmStatusUnknown;
    if(litert_lm_stream_chunk_is_final(chunk,&final)!=kLiteRtLmStatusOk)return;
    if(final) {
        (void)litert_lm_stream_chunk_get_status_code(chunk,&status);
        pthread_mutex_lock(&c->lock);c->final=true;c->final_status=status;pthread_cond_broadcast(&c->changed);pthread_mutex_unlock(&c->lock);
        return;
    }
    if(litert_lm_stream_chunk_get_text(chunk,&text)!=kLiteRtLmStatusOk||!text||!*text||strlen(text)>8192)return;
    pthread_mutex_lock(&c->lock);
    if(c->requested){pthread_mutex_unlock(&c->lock);return;}
    c->first=strdup(text);if(!c->first){pthread_mutex_unlock(&c->lock);return;}
    c->requested=true;pthread_mutex_unlock(&c->lock);
    status=litert_lm_conversation_cancel_process(c->conv);
    pthread_mutex_lock(&c->lock);c->cancel_status=status;c->acked=true;pthread_cond_broadcast(&c->changed);pthread_mutex_unlock(&c->lock);
}
/* Cancel after an actual nonempty non-final chunk. Never reuse conversation. */
char *bob_cancel_probe(const char *system_json,const char *user_json) {
    Turn t={0};Cancel c={0};char *first=NULL;
    if(turn_open(&t,system_json,user_json,NULL))return NULL;
    pthread_mutex_init(&c.lock,NULL);pthread_cond_init(&c.changed,NULL);c.conv=t.conv;
    CHECK_AT(46,litert_lm_conversation_send_message_stream(t.conv,user_json,NULL,t.args,canceled_chunk,&c));
    struct timespec deadline;clock_gettime(CLOCK_REALTIME,&deadline);deadline.tv_sec+=120;
    pthread_mutex_lock(&c.lock);
    while(!c.final||(c.requested&&!c.acked)){
      if(pthread_cond_timedwait(&c.changed,&c.lock,&deadline)!=0){
        /* Own disposable worker only; never free live callback state. */
        _exit(46);
      }
    }
    pthread_mutex_unlock(&c.lock);
    /* Final callback observed. Do not reuse cancelled conversation: only delete. */
    if(!c.requested||!c.acked||!c.final||c.cancel_status!=kLiteRtLmStatusOk||c.final_status!=kLiteRtLmStatusCancelled) {last_error=47;goto fail;}
    first=c.first;c.first=NULL;
fail:
    turn_close(&t);free(c.first);pthread_cond_destroy(&c.changed);pthread_mutex_destroy(&c.lock);
    return first;
}
