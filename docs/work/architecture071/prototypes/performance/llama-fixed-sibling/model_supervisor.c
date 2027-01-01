/* HOLD no-model probe. Fixed executable, two fixed operations, no user command/PID/path. */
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
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
static volatile sig_atomic_t stopping;
static void request_stop(int sig){(void)sig;stopping=1;}
static long long mono_ms(void){struct timespec t;if(clock_gettime(CLOCK_MONOTONIC,&t))_exit(125);return ((long long)t.tv_sec)*1000+t.tv_nsec/1000000;}
static bool control_hup(int ms){struct pollfd p={.fd=STDIN_FILENO,.events=POLLIN};int n=poll(&p,1,ms);return n<0?errno!=EINTR:n>0&&(p.revents&(POLLIN|POLLHUP|POLLERR|POLLNVAL));}
static int arm_parent(pid_t parent,int sig){if(parent<=1||getppid()!=parent)return -1;if(prctl(PR_SET_PDEATHSIG,sig,0L,0L,0L)<0)return -1;return getppid()==parent?0:-1;}
static int sibling(char *out,size_t cap,char *lib,size_t libc){
 ssize_t n=readlink("/proc/self/exe",out,cap-1);if(n<=0||(size_t)n>=cap-1)return -1;out[n]=0;char *slash=strrchr(out,'/');if(!slash)return -1;
 const char fixed[]="/libagent_server.so";if((size_t)(slash-out)+sizeof fixed>cap)return -1;
 if(snprintf(lib,libc,"LD_LIBRARY_PATH=%.*s",(int)(slash-out),out)>=(int)libc)return -1;
 memcpy(slash,fixed,sizeof fixed);struct stat st;if(lstat(out,&st)||!S_ISREG(st.st_mode)||(st.st_mode&S_IXUSR)==0)return -1;return 0;
}
static bool generation(const char *s){if(strlen(s)!=32)return false;for(int i=0;i<32;i++)if(!((s[i]>='0'&&s[i]<='9')||(s[i]>='a'&&s[i]<='f')))return false;return true;}
static bool invalid_fixture(void){int fd=open("invalid-model071.gguf",O_RDONLY|O_NOFOLLOW|O_CLOEXEC);if(fd<0)return false;struct stat st;char b[4];bool ok=!fstat(fd,&st)&&S_ISREG(st.st_mode)&&st.st_size==4&&read(fd,b,4)==4&&!memcmp(b,"NOPE",4);close(fd);return ok;}
static int signal_owned(pid_t child,int sig){if(child<=1)return -1;if(kill(child,sig)<0&&errno!=ESRCH)return -1;return 0;}
int main(int argc,char **argv){
 if(argc!=3||!generation(argv[1])||(strcmp(argv[2],"version")&&strcmp(argv[2],"invalid")))return 64;
 const char *gen=argv[1],*mode=argv[2];bool invalid=!strcmp(mode,"invalid");
 struct stat st;if(fstat(STDIN_FILENO,&st)||!S_ISFIFO(st.st_mode))return 65;
 struct sigaction sa={0};sa.sa_handler=request_stop;sigemptyset(&sa.sa_mask);
 if(sigaction(SIGTERM,&sa,0)||sigaction(SIGINT,&sa,0)||sigaction(SIGHUP,&sa,0))return 65;
 struct sigaction no_pipe={0};no_pipe.sa_handler=SIG_IGN;sigemptyset(&no_pipe.sa_mask);if(sigaction(SIGPIPE,&no_pipe,0))return 65;
 pid_t parent=getppid();if(arm_parent(parent,SIGTERM)||stopping||control_hup(0))return 65;
 char path[PATH_MAX],lib[PATH_MAX+32];if(sibling(path,sizeof path,lib,sizeof lib))return 66;
 if(invalid&&(!invalid_fixture()||!lstat("llama-probe071.sock",&st)||errno!=ENOENT))return 66;
 umask(077);int log=open("engine071.log",O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW|O_CLOEXEC,0600);if(log<0)return 66;
 int gate[2];if(pipe2(gate,O_CLOEXEC)){close(log);return 67;}
 pid_t supervisor=getpid();pid_t child=fork();if(child<0){close(gate[0]);close(gate[1]);close(log);return 67;}
 if(child==0){
  close(gate[1]);if(arm_parent(supervisor,SIGKILL))_exit(125);
  struct sigaction def={0};def.sa_handler=SIG_DFL;sigemptyset(&def.sa_mask);
  if(sigaction(SIGTERM,&def,0)||sigaction(SIGINT,&def,0)||sigaction(SIGHUP,&def,0)||sigaction(SIGPIPE,&def,0))_exit(125);
  char go;if(read(gate[0],&go,1)!=1||go!='G')_exit(125);close(gate[0]);
  int in=open("/dev/null",O_RDONLY|O_CLOEXEC);if(in<0||dup2(in,STDIN_FILENO)<0||dup2(log,STDOUT_FILENO)<0||dup2(log,STDERR_FILENO)<0)_exit(125);if(in!=STDIN_FILENO)close(in);close(log);
  struct rlimit cap={.rlim_cur=65536,.rlim_max=65536};if(setrlimit(RLIMIT_FSIZE,&cap))_exit(125);
  char *env[]={lib,"TMPDIR=.","HOME=.","PATH=/system/bin",0};
  char *version_args[]={path,"--version",0};
  char *invalid_args[]={path,"-m","invalid-model071.gguf","--host","llama-probe071.sock","--parallel","1","-c","2048","-t","1","--no-ui","--cache-ram","0","-ngl","0",0};
  execve(path,invalid?invalid_args:version_args,env);_exit(127);
 }
 close(gate[0]);close(log);
 // Owner verifies exact live fork ancestry before fixed GO byte. No model args.
 printf("SPAWN gen=%s mode=%s parent=%ld self=%ld child=%ld\n",gen,mode,(long)parent,(long)supervisor,(long)child);fflush(stdout);
 bool go=false;long long start_deadline=mono_ms()+3000;char c;
 while(!stopping&&mono_ms()<start_deadline){if(control_hup(30)){if(read(STDIN_FILENO,&c,1)==1&&c=='G')go=true;break;}}
 if(go&&!stopping&&write(gate[1],"G",1)==1){printf("GO gen=%s child=%ld\n",gen,(long)child);fflush(stdout);}else{stopping=1;go=false;}
 close(gate[1]);
 int phase=0,status=0;long long deadline=0,run_deadline=mono_ms()+10000;bool uncertain=false;
 for(;;){
  pid_t r=waitpid(child,&status,WNOHANG);
  if(r==child){printf("REAPED gen=%s child=%ld phase=%d exit=%d signal=%d\n",gen,(long)child,phase,WIFEXITED(status)?WEXITSTATUS(status):-1,WIFSIGNALED(status)?WTERMSIG(status):0);fflush(stdout);
   if(!go||phase)return 75;
   return WIFEXITED(status)?WEXITSTATUS(status):128+WTERMSIG(status);}
  if(r<0&&errno!=EINTR){fprintf(stderr,"UNCERTAIN waitpid\n");return 75;}if(r<0)continue;
  if(!phase&&(stopping||control_hup(0)||mono_ms()>=run_deadline)){if(signal_owned(child,SIGTERM)){fprintf(stderr,"UNCERTAIN TERM\n");return 75;}phase=1;deadline=mono_ms()+300;printf("TERM_OWNED gen=%s child=%ld\n",gen,(long)child);fflush(stdout);}
  else if(phase==1&&mono_ms()>=deadline){if(signal_owned(child,SIGKILL)){fprintf(stderr,"UNCERTAIN KILL\n");return 75;}phase=2;deadline=mono_ms()+2000;printf("KILL_OWNED gen=%s child=%ld\n",gen,(long)child);fflush(stdout);}
  else if(phase==2&&!uncertain&&mono_ms()>=deadline){uncertain=true;fprintf(stderr,"UNCERTAIN child still resident after bounded force wait\n");fflush(stderr);}
  if(!phase){if(control_hup(30))stopping=1;}else{struct timespec delay={.tv_sec=0,.tv_nsec=30000000L};nanosleep(&delay,0);}
 }
}
