// Isolated QA-only no-weight worker. Never accepts a user path, prompt, output path,
// model bytes other than exact empty GGUF fixture, or real model license acceptance.
#include "stable-diffusion.h"
#include "ggml-backend.h"
#include <cerrno>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <cstdint>
#include <sys/stat.h>
#include <sys/resource.h>
#include <unistd.h>
#include <fcntl.h>
#include <chrono>
#include <signal.h>
#include <atomic>
#include "worker_scope.h"
using namespace bob_scope;
namespace {
struct Evidence {std::atomic<unsigned> errors{0}, loader{0}, version{0};};
void quiet_log(sd_log_level_t level,const char* text,void* opaque) {
    auto* e=static_cast<Evidence*>(opaque);
    if(!text)return;
    if(level==SD_LOG_ERROR)++e->errors;
    if(std::strstr(text,"init model loader from file failed"))++e->loader;
    if(std::strstr(text,"get sd version from file failed"))++e->version;
}
bool limits() {
    struct rlimit a{512u*1024u*1024u,512u*1024u*1024u}, c{10,10}, f{1024u*1024u,1024u*1024u}, z{0,0};
    return setrlimit(RLIMIT_AS,&a)==0 && setrlimit(RLIMIT_CPU,&c)==0 && setrlimit(RLIMIT_FSIZE,&f)==0 && setrlimit(RLIMIT_CORE,&z)==0;
}
bool fixed_registry() {
    // Official sd.cpp load_all_once skips dynamic search if CPU already registered.
    // Do not call it with absent/extra device registry, or a backend search env var.
    if(std::getenv("GGML_BACKEND_PATH") || std::getenv("SD_VK_DEVICE") || std::getenv("SD_MMAP_FLAGS") ||
       std::getenv("LD_PRELOAD") || std::getenv("LD_LIBRARY_PATH"))return false;
    if(ggml_backend_reg_count()!=1 || ggml_backend_dev_count()!=1)return false;
    auto d=ggml_backend_dev_get(0);
    auto reg=ggml_backend_dev_backend_reg(d);
    return d && reg && ggml_backend_dev_type(d)==GGML_BACKEND_DEVICE_TYPE_CPU &&
           std::strcmp(ggml_backend_reg_name(reg),"CPU")==0;
}
int hold(const char* code) {std::printf("HOLD %s output=none\n",code);return 20;}
// Exact fixed, bounded output parameters; no arbitrary prompt or arguments.
// Current QA always calls this with null ctx after actual missing/empty model load fails.
// Actual generate_image() is linked and must return false, reset both outputs. A future
// independently authorized real model worker is a separate build, not enabled by this QA.
bool actual_null_generation(sd_ctx_t* ctx) {
    sd_img_gen_params_t p{};
    sd_img_gen_params_init(&p);
    p.prompt="synthetic test of a ceramic cup on a plain table";
    p.negative_prompt="";
    p.width=p.height=512;p.batch_count=1;p.seed=17;
    p.sample_params.sample_steps=1;
    p.sample_params.sample_method=EULER_A_SAMPLE_METHOD;
    p.sample_params.guidance.txt_cfg=1.0f;
    sd_image_t* images=nullptr; int count=-1;
    bool ok=generate_image(ctx,&p,&images,&count);
    bool held=!ok && !images && count==0;
    if(images && count>=0 && count<=1)free_sd_images(images,count);
    return held;
}
}
int main(int argc,char** argv) {
    if(argc!=2)return hold("fixed_mode_required");
    bool empty=std::strcmp(argv[1],"--qa-empty-gguf")==0;
    if(!empty && std::strcmp(argv[1],"--qa-missing")!=0)return hold("unsupported_mode");
    if(std::strcmp(sd_commit(),"b7a74e6")!=0 || !limits())return hold("engine_or_limits");
    alarm(15);
    int dir=open(".",O_RDONLY|O_DIRECTORY|O_CLOEXEC|O_NOFOLLOW);
    if(dir<0 || !private_dir(dir) || !absent(dir,OUT) || !absent(dir,OUT_TMP) || !expected_model(dir,empty))return hold("private_fixture_scope");
    if(!fixed_registry())return hold("cpu_registry_or_environment");
    auto start=std::chrono::steady_clock::now();
    Evidence evidence{};
    sd_set_log_callback(quiet_log,&evidence);
    sd_ctx_params_t params{};
    sd_ctx_params_init(&params);
    params.model_path=MODEL;params.n_threads=2;
    params.backend="CPU";params.params_backend="CPU";
    params.auto_fit=false;params.disable_prefetch=true;
    params.conditioning_cache_size=0;params.enable_mmap=false;
    params.rng_type=CPU_RNG;params.sampler_rng_type=CPU_RNG;
    try {
        sd_ctx_t* ctx=new_sd_ctx(&params); // real inference-context load entrypoint, no mock.
        if(ctx){free_sd_ctx(ctx);return hold("unexpected_model_context");}
        if(!actual_null_generation(ctx))return hold("null_generation_not_held");
    } catch(...) {return hold("engine_exception");}
    if(!expected_model(dir,empty) || !absent(dir,OUT) || !absent(dir,OUT_TMP))return hold("fixture_or_output_changed");
    close(dir);
    struct rusage ru{};
    if(getrusage(RUSAGE_SELF,&ru)!=0)return hold("resource_measurement");
    auto ms=std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now()-start).count();
    // Require actual engine-reported error, not merely host precheck.
    if(evidence.errors.load()<1 || (evidence.loader.load()==0 && evidence.version.load()==0))return hold("missing_engine_failure_evidence");
    alarm(0);
    std::printf("PASS actual no-weight worker %s new_sd_ctx=null generate_image=false images=null count=0 errors=%u loader=%u version=%u maxrss_kib=%ld elapsed_ms=%lld output=none\n",empty?"empty_gguf":"missing",evidence.errors.load(),evidence.loader.load(),evidence.version.load(),ru.ru_maxrss,(long long)ms);
    return 0;
}
