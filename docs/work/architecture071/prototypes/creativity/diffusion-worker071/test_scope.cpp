#include "worker_scope.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>
#include <cstdlib>
#include <sys/stat.h>
#include <unistd.h>
#include <fcntl.h>
using namespace bob_scope;
int main() {
    char p[]="/tmp/bob-worker-scope-test-XXXXXX";
    assert(mkdtemp(p));int dir=open(p,O_DIRECTORY|O_RDONLY|O_CLOEXEC|O_NOFOLLOW);assert(dir>=0);
    assert(private_dir(dir));assert(expected_model(dir,false));assert(!expected_model(dir,true));
    int f=openat(dir,MODEL,O_CREAT|O_EXCL|O_WRONLY|O_NOFOLLOW,0600);assert(f>=0);
    assert(write(f,EMPTY_GGUF,sizeof EMPTY_GGUF)==(ssize_t)sizeof EMPTY_GGUF);close(f);
    assert(expected_model(dir,true));assert(!expected_model(dir,false));
    assert(fchmodat(dir,MODEL,0644,0)==0);assert(!expected_model(dir,true));
    assert(fchmodat(dir,MODEL,0600,0)==0);assert(expected_model(dir,true));
    assert(linkat(dir,MODEL,dir,"hardlink",0)==0);assert(!expected_model(dir,true));
    assert(unlinkat(dir,"hardlink",0)==0);assert(expected_model(dir,true));
    assert(renameat(dir,MODEL,dir,"original")==0);
    assert(symlinkat("original",dir,MODEL)==0);assert(!expected_model(dir,true));assert(!expected_model(dir,false));
    assert(unlinkat(dir,MODEL,0)==0);
    f=openat(dir,MODEL,O_CREAT|O_EXCL|O_WRONLY|O_NOFOLLOW,0600);assert(f>=0);
    assert(write(f,"bad",3)==3);close(f);assert(!expected_model(dir,true));
    f=openat(dir,OUT,O_CREAT|O_EXCL|O_WRONLY|O_NOFOLLOW,0600);assert(f>=0);assert(write(f,"keep",4)==4);close(f);
    assert(!absent(dir,OUT));assert(absent(dir,OUT_TMP));
    assert(fchmod(dir,0755)==0);assert(!private_dir(dir));assert(fchmod(dir,0700)==0);
    for(const char* x:{MODEL,"original",OUT})assert(unlinkat(dir,x,0)==0);
    close(dir);assert(rmdir(p)==0);
    puts("PASS actual shared worker host scope: private directory, missing, exact empty GGUF, permissions, hardlink, symlink, corrupt, existing output");
}
