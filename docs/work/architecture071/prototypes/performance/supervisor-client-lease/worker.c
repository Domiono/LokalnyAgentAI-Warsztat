/* Synthetic test executable, fixed behavior; never an arbitrary command. */
#define _GNU_SOURCE
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
int main(int argc,char **argv){
 if(argc!=2||(strcmp(argv[1],"normal")&&strcmp(argv[1],"stubborn")))return 64;
 if(!strcmp(argv[1],"stubborn")){struct sigaction sa={0};sa.sa_handler=SIG_IGN;sigemptyset(&sa.sa_mask);if(sigaction(SIGTERM,&sa,0))return 65;}
 printf("WORKER_READY self=%ld parent=%ld mode=%s\n",(long)getpid(),(long)getppid(),argv[1]);fflush(stdout);
 for(;;)pause();
}
