package pl.localagent.ai;
final class ModelProfiles {
    final String name,url,sha,filename; final long size;
    private ModelProfiles(String n,String f,String u,long s,String h){name=n;filename=f;url=u;size=s;sha=h;}
    static final ModelProfiles THREE=new ModelProfiles("Qwen Coder 3B (tylko badania/testy)","model.gguf",
        "https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct-GGUF/resolve/main/qwen2.5-coder-3b-instruct-q4_k_m.gguf",
        2104932800L,"724fb256bec1ff062b2f65e4569e871ad2e95ab2a3989723d1769c54294730b7");
    static final ModelProfiles FOUR=new ModelProfiles("Qwen3 4B (podgląd rozmowy, Apache 2.0)","qwen3-4b-chat.gguf",
        "https://huggingface.co/Qwen/Qwen3-4B-GGUF/resolve/main/Qwen3-4B-Q4_K_M.gguf",
        2497280256L,"7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5");
    static final ModelProfiles CODE_FOUR=new ModelProfiles("Qwen3 4B (programowanie, testowy)","qwen3-4b-code.gguf",
        "https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/resolve/main/Qwen3-4B-Instruct-2507-Q4_K_M.gguf",
        2497281120L,"3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597");
    static final ModelProfiles SEVEN=new ModelProfiles("Qwen Coder 7B","model-7b.gguf",
        "https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF/resolve/main/qwen2.5-coder-7b-instruct-q4_k_m.gguf",
        4683073536L,"509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c");
    static final ModelProfiles BIELIK_SMALL=new ModelProfiles("Bielik 1,5B (polska rozmowa, Apache 2.0)","bielik-15b-chat.gguf",
        "https://huggingface.co/speakleash/Bielik-1.5B-v3.0-Instruct-GGUF/resolve/d3f43577b7b23c3e8a9671e1b35d26d74736277f/Bielik-1.5B-v3.0-Instruct.Q8_0.gguf",
        1699568288L,"014fc8a22eb85c557e395476071bacd14dd8c8a69dedb96e5dd17e8bb7cee9c3");
    static final ModelProfiles BIELIK_LARGE=new ModelProfiles("Bielik 4,5B (polska rozmowa, Apache 2.0)","bielik-45b-chat.gguf",
        "https://huggingface.co/speakleash/Bielik-4.5B-v3.0-Instruct-GGUF/resolve/f9b3ef0abcc8c37136800c6c66b46d8d9ea60830/Bielik-4.5B-v3.0-Instruct.Q8_0.gguf",
        5061215424L,"77eafc61197b394566939c7963c66861bb284eec6b183c56f5e531116b724aa6");
    static final ModelProfiles BIELIK_COMPACT=new ModelProfiles("Bielik 4,5B Q4 (konwersja Second State, Apache 2.0)","bielik-45b-q4-chat.gguf",
        "https://huggingface.co/gaianet/Bielik-4.5B-v3.0-Instruct-GGUF/resolve/8a83f6c57d59b7fc1407eaa66e2f43186aa1a0fc/Bielik-4.5B-v3.0-Instruct-Q4_K_M.gguf",
        2878886912L,"39fb78db7c5e1582d3ef5bded109cd98606aabd5acbb5c98601155174b6763e1");
    static boolean compact(String file){return BIELIK_COMPACT.filename.equals(file);}
    static ModelProfiles byFile(String file){for(ModelProfiles p:new ModelProfiles[]{THREE,FOUR,CODE_FOUR,SEVEN,BIELIK_SMALL,BIELIK_LARGE,BIELIK_COMPACT})if(p.filename.equals(file))return p;return null;}
    static boolean qwen3(String file){return FOUR.filename.equals(file);}
    static boolean preview(String file){return qwen3(file)||BIELIK_SMALL.filename.equals(file)||BIELIK_LARGE.filename.equals(file)||compact(file);}
    static String selected(String file,boolean legacy7){return byFile(file)!=null?file:(legacy7?SEVEN.filename:THREE.filename);}
    static long estimatedRam(long size){return Math.max(size+1536L*1024*1024,(size==FOUR.size||size==BIELIK_COMPACT.size)? (long)(5.4*1024*1024*1024):size==SEVEN.size?(long)(8.2*1024*1024*1024):size==CODE_FOUR.size?(long)(6.2*1024*1024*1024):0L);}
    static boolean fitsRam(long available,long modelSize){return available>=estimatedRam(modelSize);}
}
