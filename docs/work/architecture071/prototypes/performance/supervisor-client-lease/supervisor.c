/* Research-only fixed synthetic app-private sibling, no user command/PID. */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <poll.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static volatile sig_atomic_t stopping;
static void request_stop(int sig){(void)sig;stopping=1;}
static long long mono_ms(void){struct timespec t;if(clock_gettime(CLOCK_MONOTONIC,&t))_exit(125);return ((long long)t.tv_sec)*1000+t.tv_nsec/1000000;}
static bool control_hup(int ms){
 struct pollfd p={.fd=STDIN_FILENO,.events=POLLIN};int n=poll(&p,1,ms);
 if(n<0)return errno!=EINTR;
 // Only EOF or unexpected input means cancel; no executable input protocol.
 return n>0&&(p.revents&(POLLIN|POLLHUP|POLLERR|POLLNVAL));
}
static int arm_parent(pid_t parent,int sig){
 if(parent<=1||getppid()!=parent)return -1;
 if(prctl(PR_SET_PDEATHSIG,sig,0L,0L,0L)<0)return -1;
 return getppid()==parent?0:-1;
}
static int sibling(char *out,size_t cap){
 ssize_t n=readlink("/proc/self/exe",out,cap-1);if(n<=0||(size_t)n>=cap-1)return -1;out[n]=0;
 char *slash=strrchr(out,'/');if(!slash)return -1;
#ifdef __ANDROID__
 const char fixed[]="/libbob_qa_worker.so";
#else
 const char fixed[]="/bob_qa_worker";
#endif
 if((size_t)(slash-out)+sizeof fixed>cap)return -1;
 memcpy(slash,fixed,sizeof fixed);
 struct stat st;if(lstat(out,&st)||!S_ISREG(st.st_mode)||(st.st_mode&S_IXUSR)==0)return -1;
 return 0;
}
static int signal_owned(pid_t child,int sig){
 // Only the result of our own successful fork, never an input or process search.
 // Single waitpid owner; an unreaped direct child's PID cannot be reused.
 if(child<=1)return -1;
 if(kill(child,sig)<0&&errno!=ESRCH)return -1;
 return 0;
}
int main(int argc,char **argv){
 if(argc!=2||(strcmp(argv[1],"normal")&&strcmp(argv[1],"stubborn")&&strcmp(argv[1],"qa-self-crash")))return 64;
 bool qa_crash=!strcmp(argv[1],"qa-self-crash");
 // No input PID. Capture kernel parent and require the inherited private pipe.
 struct stat st;if(fstat(STDIN_FILENO,&st)||!S_ISFIFO(st.st_mode))return 65;
 struct sigaction sa={0};sa.sa_handler=request_stop;sigemptyset(&sa.sa_mask);
 if(sigaction(SIGTERM,&sa,0)||sigaction(SIGINT,&sa,0)||sigaction(SIGHUP,&sa,0))return 65;
 // The owning Android process may die and close its output pipe. Preserve
 // owned-child cleanup even if reporting fails; no SIGPIPE on supervisor.
 struct sigaction no_pipe={0};no_pipe.sa_handler=SIG_IGN;sigemptyset(&no_pipe.sa_mask);
 if(sigaction(SIGPIPE,&no_pipe,0))return 65;
 pid_t parent=getppid();if(arm_parent(parent,SIGTERM)||stopping||control_hup(0))return 65;
 char path[PATH_MAX];if(sibling(path,sizeof path))return 66;
 pid_t supervisor=getpid();pid_t child=fork();
 if(child<0)return 67;
 if(child==0){
  // If supervisor dies unexpectedly, direct child receives SIGKILL.
  if(arm_parent(supervisor,SIGKILL))_exit(125);
  struct sigaction def={0};def.sa_handler=SIG_DFL;sigemptyset(&def.sa_mask);
  if(sigaction(SIGTERM,&def,0)||sigaction(SIGINT,&def,0)||sigaction(SIGHUP,&def,0)||sigaction(SIGPIPE,&def,0))_exit(125);
  int in=open("/dev/null",O_RDONLY|O_CLOEXEC);if(in<0||dup2(in,STDIN_FILENO)<0)_exit(125);if(in!=STDIN_FILENO)close(in);
  char *args[]={path,qa_crash?"stubborn":argv[1],0};execv(path,args);_exit(127);
 }
 // From here no other code reaps this child. Never signal unrelated PIDs.
 printf("SUPERVISOR parent=%ld self=%ld child=%ld\n",(long)parent,(long)supervisor,(long)child);fflush(stdout);
 int phase=0,status=0;long long deadline=0;bool uncertain=false;
 long long crash_deadline=mono_ms()+1500;
 for(;;){
  pid_t r=waitpid(child,&status,WNOHANG);
  if(r==child){
   printf("REAPED child=%ld phase=%d exit=%d signal=%d\n",(long)child,phase,WIFEXITED(status)?WEXITSTATUS(status):-1,WIFSIGNALED(status)?WTERMSIG(status):0);fflush(stdout);
   if(phase)return 0;
   return WIFEXITED(status)?WEXITSTATUS(status):128+WTERMSIG(status);
  }
  if(r<0&&errno!=EINTR){fprintf(stderr,"UNCERTAIN waitpid\n");return 75;}
  if(r<0)continue;
  // Synthetic QA-only exact self-death action, never a user/program command.
  if(qa_crash&&!phase&&mono_ms()>=crash_deadline){
   printf("QA_SELF_CRASH self=%ld\n",(long)supervisor);fflush(stdout);
   raise(SIGKILL);_exit(125);
  }
  if(!phase&&(stopping||control_hup(0))){
   if(signal_owned(child,SIGTERM)){fprintf(stderr,"UNCERTAIN TERM\n");return 75;}
   phase=1;deadline=mono_ms()+300;
   printf("TERM_OWNED child=%ld\n",(long)child);fflush(stdout);
  }else if(phase==1&&mono_ms()>=deadline){
   if(signal_owned(child,SIGKILL)){fprintf(stderr,"UNCERTAIN KILL\n");return 75;}
   phase=2;deadline=mono_ms()+2000;
   printf("KILL_OWNED child=%ld\n",(long)child);fflush(stdout);
  }else if(phase==2&&!uncertain&&mono_ms()>=deadline){
   // Fail closed to Java: keep supervisor resident until actual waitpid.
   // No success signal, no busy loop, no second model. Kernel may defer
   // SIGKILL on an uninterruptible child; do not pretend it was reaped.
   uncertain=true;fprintf(stderr,"UNCERTAIN child still resident after bounded force wait\n");fflush(stderr);
  }
  if(!phase){if(control_hup(30))stopping=1;}
  else{struct timespec delay={.tv_sec=0,.tv_nsec=30000000L};nanosleep(&delay,0);}
 }
}
