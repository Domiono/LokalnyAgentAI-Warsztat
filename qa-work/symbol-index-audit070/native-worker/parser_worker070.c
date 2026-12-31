/* Experimental read-only syntax worker; no project file names, no execution. */
#define _POSIX_C_SOURCE 200809L
#include <tree_sitter/api.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#include <sys/resource.h>
#include <unistd.h>
#include <errno.h>
extern const TSLanguage *tree_sitter_cpp(void);
extern const TSLanguage *tree_sitter_kotlin(void);
extern const TSLanguage *tree_sitter_gdscript(void);
#define INPUT_MAX 80000u
#define NODE_MAX 50000u
#define OUTPUT_MAX (4u*1024u*1024u)
#define DEPTH_MAX 128u
typedef struct { char data[INPUT_MAX+1]; uint32_t len; uint64_t deadline; } Input;
static uint64_t now_ms(void) {
 struct timespec t;
 if(clock_gettime(CLOCK_MONOTONIC,&t)!=0) _exit(70);
 return (uint64_t)t.tv_sec*1000u+(uint64_t)t.tv_nsec/1000000u;
}
static const char *read_input(void *payload,uint32_t offset,TSPoint point,uint32_t *read){
 (void)point;Input *i=payload;
 if(offset>=i->len){*read=0;return "";}
 *read=i->len-offset;return i->data+offset;
}
static bool progress(TSParseState *s){return now_ms()>((Input*)s->payload)->deadline;}
static int limit(int item,rlim_t n){struct rlimit r={n,n};return setrlimit(item,&r);}
static unsigned rows=0,bytes=0;
static int emit(TSNode n,unsigned depth,const char *field, uint64_t deadline) {
 if(depth>DEPTH_MAX || ++rows>NODE_MAX || now_ms()>deadline) return 0;
 TSPoint start=ts_node_start_point(n);const char *name=ts_node_type(n);
 if(!name||strlen(name)>100||(field&&strlen(field)>100))return 0;
 char row[320];int count=snprintf(row,sizeof(row),"%u\t%s\t%s\t%u\t%u\t%u\t%u\n",
 depth,name,field?field:"-",ts_node_start_byte(n),ts_node_end_byte(n),start.row,start.column);
 if(count<1||count>=(int)sizeof(row)||bytes+(unsigned)count>OUTPUT_MAX)return 0;
 if(fwrite(row,1,(size_t)count,stdout)!=(size_t)count)return 0;
 bytes+=(unsigned)count;
 uint32_t c=ts_node_named_child_count(n);
 for(uint32_t j=0;j<c;j++){
  TSNode ch=ts_node_named_child(n,j);
  if(!emit(ch,depth+1,ts_node_field_name_for_named_child(n,j),deadline))return 0;
 }
 return 1;
}
int main(int argc,char **argv){
 if(argc!=2)return 64;
 const TSLanguage *lang=NULL;
 if(!strcmp(argv[1],"cpp"))lang=tree_sitter_cpp();
 else if(!strcmp(argv[1],"kotlin"))lang=tree_sitter_kotlin();
 else if(!strcmp(argv[1],"gdscript"))lang=tree_sitter_gdscript();
 else return 64;
 if(limit(RLIMIT_AS,128u*1024u*1024u)||limit(RLIMIT_CPU,2)||limit(RLIMIT_CORE,0))return 70;
 Input i={0};size_t r=fread(i.data,1,sizeof(i.data),stdin);
 if(ferror(stdin)||r>INPUT_MAX||memchr(i.data,0,r)!=NULL)return 65;
 i.len=(uint32_t)r;i.deadline=now_ms()+500u;
 TSParser *p=ts_parser_new();
 if(!p||!ts_parser_set_language(p,lang))return 70;
 TSInput in={.payload=&i,.read=read_input,.encoding=TSInputEncodingUTF8};
 TSParseOptions opt={.payload=&i,.progress_callback=progress};
 TSTree *t=ts_parser_parse_with_options(p,NULL,in,opt);
 if(!t){ts_parser_delete(p);return 75;}
 TSNode root=ts_tree_root_node(t);
 if(ts_node_has_error(root)){ts_tree_delete(t);ts_parser_delete(p);return 65;}
 printf("TS070\t%u\n",ts_language_abi_version(lang));
 int ok=emit(root,0,NULL,now_ms()+500u);
 ts_tree_delete(t);ts_parser_delete(p);
 if(!ok)return 75;
 printf("END\t%u\n",rows);
 return fflush(stdout)?70:0;
}
