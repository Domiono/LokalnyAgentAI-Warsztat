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
    static boolean preview(String file){return FOUR.filename.equals(file);}
    static String selected(String file,boolean legacy7){
        if(THREE.filename.equals(file)||FOUR.filename.equals(file)||SEVEN.filename.equals(file))return file;
        return legacy7?SEVEN.filename:THREE.filename;
    }
    static long estimatedRam(long size){return size+1536L*1024*1024;}
}
