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
    static final ModelProfiles SEVEN=new ModelProfiles("Qwen Coder 7B","model-7b.gguf",
        "https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF/resolve/main/qwen2.5-coder-7b-instruct-q4_k_m.gguf",
        4683073536L,"509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c");
    static final ModelProfiles BIELIK_SMALL=new ModelProfiles("Bielik 1,5B (polska rozmowa, Apache 2.0)","bielik-15b-chat.gguf",
        "https://huggingface.co/speakleash/Bielik-1.5B-v3.0-Instruct-GGUF/resolve/d3f43577b7b23c3e8a9671e1b35d26d74736277f/Bielik-1.5B-v3.0-Instruct.Q8_0.gguf",
        1699568288L,"014fc8a22eb85c557e395476071bacd14dd8c8a69dedb96e5dd17e8bb7cee9c3");
    static final ModelProfiles BIELIK_LARGE=new ModelProfiles("Bielik 4,5B (polska rozmowa, Apache 2.0)","bielik-45b-chat.gguf",
        "https://huggingface.co/speakleash/Bielik-4.5B-v3.0-Instruct-GGUF/resolve/f9b3ef0abcc8c37136800c6c66b46d8d9ea60830/Bielik-4.5B-v3.0-Instruct.Q8_0.gguf",
        5061215424L,"77eafc61197b394566939c7963c66861bb284eec6b183c56f5e531116b724aa6");
    static ModelProfiles byFile(String file){for(ModelProfiles p:new ModelProfiles[]{THREE,FOUR,SEVEN,BIELIK_SMALL,BIELIK_LARGE})if(p.filename.equals(file))return p;return null;}
    static boolean qwen3(String file){return FOUR.filename.equals(file);}
    static boolean preview(String file){return qwen3(file)||BIELIK_SMALL.filename.equals(file)||BIELIK_LARGE.filename.equals(file);}
    static String selected(String file,boolean legacy7){return byFile(file)!=null?file:(legacy7?SEVEN.filename:THREE.filename);}
    static long estimatedRam(long size){return size+1536L*1024*1024;}
}
