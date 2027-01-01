/* Host-only mechanical fixture, NEVER packaged or accepted as llama.cpp. */
#include <stdio.h>
#include <string.h>
int main(int argc,char**argv){
 if(argc==2&&!strcmp(argv[1],"--version")){puts("synthetic version");return 0;}
 if(argc==16&&!strcmp(argv[1],"-m")&&!strcmp(argv[2],"invalid-model071.gguf")&&!strcmp(argv[3],"--host")&&!strcmp(argv[4],"llama-probe071.sock")){puts("synthetic invalid");return 1;}
 return 67;
}
