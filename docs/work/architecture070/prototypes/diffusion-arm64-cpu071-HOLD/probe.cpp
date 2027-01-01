// No external inputs, models, prompts, files, downloads or network actions.
#include "stable-diffusion.h"
#include "ggml.h"
#include "ggml-backend.h"
#include "ggml-alloc.h"
#include <cstdio>
#include <cstring>
#include <cmath>
#include <sys/resource.h>
#include <unistd.h>
#include <chrono>
int main(int argc, char **) {
    if (argc != 1) return 2;
    const auto start = std::chrono::steady_clock::now();
    if (std::strcmp(sd_commit(),"b7a74e6") != 0) return 3;
    // Explicit static registry only; no arbitrary load_all() from filesystem.
    ggml_backend_dev_t dev = nullptr;
    for (size_t i = 0; i < ggml_backend_dev_count(); ++i) {
        auto d = ggml_backend_dev_get(i);
        if(ggml_backend_dev_type(d)==GGML_BACKEND_DEVICE_TYPE_CPU) dev=d;
    }
    if(!dev) { std::puts("HOLD no requested backend; no fallback accepted"); return 4; }
    auto backend = ggml_backend_dev_init(dev,nullptr);
    if(!backend) return 5;
    ggml_init_params p{1024*1024,nullptr,true};
    auto ctx=ggml_init(p);
    if(!ctx) return 6;
    auto a=ggml_new_tensor_1d(ctx,GGML_TYPE_F32,16);
    auto b=ggml_new_tensor_1d(ctx,GGML_TYPE_F32,16);
    auto c=ggml_add(ctx,a,b);
    auto g=ggml_new_graph_custom(ctx,16,false);
    ggml_build_forward_expand(g,c);
    if(!ggml_backend_dev_supports_op(dev,c)) return 7;
    auto buffer=ggml_backend_alloc_ctx_tensors(ctx,backend);
    if(!buffer) return 8;
    float av[16],bv[16],cv[16]={};
    for(int i=0;i<16;++i){av[i]=i*.25f;bv[i]=(16-i)*.5f;}
    ggml_backend_tensor_set(a,av,0,sizeof av);
    ggml_backend_tensor_set(b,bv,0,sizeof bv);
    if(ggml_backend_graph_compute(backend,g)!=GGML_STATUS_SUCCESS) return 9;
    ggml_backend_tensor_get(c,cv,0,sizeof cv);
    for(int i=0;i<16;++i) if(!std::isfinite(cv[i]) || std::fabs(cv[i]-(av[i]+bv[i]))>1e-6f) return 10;
    ggml_backend_buffer_free(buffer);
    ggml_free(ctx); ggml_backend_free(backend);
    struct rusage ru{};
    if(getrusage(RUSAGE_SELF,&ru)!=0) return 11;
    auto ms=std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now()-start).count();
    const char* kind="cpu";
    std::printf("PASS synthetic_tensor16 backend=%s page=%ld maxrss_kib=%ld elapsed_ms=%lld model=none\n",kind,sysconf(_SC_PAGESIZE),ru.ru_maxrss,(long long)ms);
    return 0;
}
