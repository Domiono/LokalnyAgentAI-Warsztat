// Disposable exact tokenizer-only native oracle; no JNI, models, network or tool authority.
#include "sentencepiece_processor.h"
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
#include <utility>
using V=std::vector<int>;
using Clock=std::chrono::steady_clock;
static void check(bool b,const char* why){if(!b)throw std::runtime_error(why);}
static const std::vector<std::pair<std::string,int>> S={{"<s>",0},{"<pad>",1},{"</s>",2},{"<unk>",3},{"<mask>",250001}};
static bool ws(uint32_t c){return (c>=9&&c<=13)||(c>=0x1c&&c<=0x20)||c==0x85||c==0xa0||c==0x1680||(c>=0x2000&&c<=0x200a)||c==0x2028||c==0x2029||c==0x202f||c==0x205f||c==0x3000;}
static std::vector<std::pair<size_t,uint32_t>> utf8(const std::string& s){
 std::vector<std::pair<size_t,uint32_t>> r;
 for(size_t i=0;i<s.size();){
  size_t at=i;unsigned char a=s[i++];uint32_t c=a;int n=0;
  if(a<0x80)n=0;
  else if(a>=0xc2&&a<=0xdf){c=a&31;n=1;}
  else if(a>=0xe0&&a<=0xef){c=a&15;n=2;}
  else if(a>=0xf0&&a<=0xf4){c=a&7;n=3;}
  else throw std::runtime_error("invalid utf8");
  check(i+static_cast<size_t>(n)<=s.size(),"truncated utf8");
  for(int j=0;j<n;j++){unsigned char b=s[i++];check((b&0xc0)==0x80,"utf8 continuation");c=(c<<6)|(b&63);}
  check((n!=1||c>=0x80)&&(n!=2||c>=0x800)&&(n!=3||c>=0x10000)&&c<=0x10ffff&&!(c>=0xd800&&c<=0xdfff),"utf8 scalar");
  r.push_back({at,c});
 }
 return r;
}
static std::string rstrip(const std::string& s){
 auto r=utf8(s);size_t n=r.size();while(n&&ws(r[n-1].second))--n;
 return n==r.size()?s:s.substr(0,r[n].first);
}
static unsigned nibble(char x){if(x>='0'&&x<='9')return x-'0';if(x>='a'&&x<='f')return x-'a'+10;throw std::runtime_error("hex");}
static std::string unhex(const std::string& h){check(h.size()%2==0&&h.size()<=16384,"hex size");std::string r;for(size_t i=0;i<h.size();i+=2)r.push_back(static_cast<char>(nibble(h[i])*16+nibble(h[i+1])));utf8(r);return r;}
static std::vector<std::string> split(const std::string& s,char delim){std::vector<std::string> r;size_t p=0;for(;;){size_t q=s.find(delim,p);if(q==std::string::npos){r.push_back(s.substr(p));return r;}r.push_back(s.substr(p,q-p));p=q+1;}}
static V ints(const std::string& s,int max){V out;for(const auto& x:split(s,',')){check(!x.empty()&&x.size()<=6,"integer width");int v=0;for(char c:x){check(c>='0'&&c<='9',"integer syntax");v=v*10+(c-'0');}check(v<=max,"integer bound");out.push_back(v);}check(!out.empty()&&out.size()<=128,"integer count");return out;}
static V encode(sentencepiece::SentencePieceProcessor& sp,const std::string& text){
 utf8(text);V payload;
 auto segment=[&](const std::string& t){V ids;check(sp.Encode(t,&ids).ok(),"encode status");for(int z:ids){check(z>=0&&z<250000,"native id bound");payload.push_back(z==0?3:z+1);}};
 size_t from=0;
 for(;;){
  size_t next=std::string::npos;int j=-1;
  for(size_t i=0;i<S.size();i++){auto p=text.find(S[i].first,from);if(p<next){next=p;j=static_cast<int>(i);}}
  if(j<0){segment(text.substr(from));break;}
  auto normal=text.substr(from,next-from);
  if(S[j].second==250001)normal=rstrip(normal);
  segment(normal);payload.push_back(S[j].second);from=next+S[j].first.size();
 }
 if(payload.size()>126)payload.resize(126);
 V ids{0};ids.insert(ids.end(),payload.begin(),payload.end());ids.push_back(2);return ids;
}
struct Row{std::string group,text;V ids,mask,types;};
static std::vector<Row> read_rows(const char* path){
 std::ifstream f(path,std::ios::binary|std::ios::ate);check(f.good()&&f.tellg()>0&&f.tellg()<=128*1024,"fixture bound");f.seekg(0);
 std::vector<Row> rows;std::string line;
 while(std::getline(f,line)){check(line.size()<=20000,"row bound");auto p=split(line,'\t');check(p.size()==5,"row fields");Row r{p[0],unhex(p[1]),ints(p[2],250001),ints(p[3],1),ints(p[4],1)};check(r.ids.size()==r.mask.size()&&r.ids.size()==r.types.size(),"row lengths");rows.push_back(std::move(r));check(rows.size()<=58,"rows bound");}
 check(rows.size()==58,"fixture completeness");return rows;
}
static long long rss(){std::ifstream f("/proc/self/status");std::string line;while(std::getline(f,line)){if(line.rfind("VmHWM:",0)==0){std::istringstream s(line.substr(6));long long k=0;s>>k;return k*1024;}}return 0;}
int main(int argc,char** argv){
 try{
  check(argc==3,"exact model and fixture only");
  std::ifstream mf(argv[1],std::ios::binary|std::ios::ate);check(mf.good()&&mf.tellg()==5069051,"tokenizer size");mf.close();
  auto rows=read_rows(argv[2]);auto start=Clock::now();sentencepiece::SentencePieceProcessor sp;
  check(sp.Load(argv[1]).ok()&&sp.GetPieceSize()==250000&&sp.unk_id()==0&&sp.IdToPiece(1)=="<s>"&&sp.IdToPiece(2)=="</s>","exact tokenizer layout");
  auto load=std::chrono::duration_cast<std::chrono::milliseconds>(Clock::now()-start).count();auto begin=Clock::now();
  std::map<std::string,int> counts;std::map<std::string,bool> seen;size_t max_tokens=0;
  for(size_t p=0;p<rows.size();){
   size_t q=p+1;while(q<rows.size()&&rows[q].group==rows[p].group)q++;
   check(q-p<=4&&!seen[rows[p].group],"group bound/duplicate");seen[rows[p].group]=true;
   std::vector<V> actual;size_t width=0;
   for(size_t i=p;i<q;i++){auto r=encode(sp,rows[i].text);width=std::max(width,r.size());actual.push_back(std::move(r));}
   auto category=rows[p].group.substr(0,rows[p].group.find('-'));
   check(category=="existing"||category=="fresh"||category=="independent","category");
   for(size_t i=p;i<q;i++){auto a=actual[i-p];V m(a.size(),1),t(width,0);a.resize(width,1);m.resize(width,0);if(a!=rows[i].ids||m!=rows[i].mask||t!=rows[i].types)throw std::runtime_error("exact mismatch row "+std::to_string(i+1));counts[category]++;max_tokens=std::max(max_tokens,width);}
   p=q;
  }
  check(counts["existing"]==10&&counts["fresh"]==28&&counts["independent"]==20&&max_tokens==128,"aggregate");
  auto elapsed=std::chrono::duration_cast<std::chrono::milliseconds>(Clock::now()-begin).count();auto peak=rss();check(peak>0&&peak<=900LL*1024*1024,"RSS bound");
#ifdef __ANDROID__
  const char* os="android";
#else
  const char* os="linux";
#endif
#if defined(__x86_64__)
  const char* arch="x86_64";
#elif defined(__aarch64__)
  const char* arch="aarch64";
#else
  const char* arch="other";
#endif
  std::cout<<"{\"status\":\"PASS_TOKENIZER_ONLY\",\"existing\":10,\"fresh\":28,\"independent\":20,\"rows\":58,\"ids_masks_types_exact\":true,\"max_tokens\":128,\"os\":\""<<os<<"\",\"arch\":\""<<arch<<"\",\"load_ms\":"<<load<<",\"encode_ms\":"<<elapsed<<",\"rss_peak_bytes\":"<<peak<<",\"model_inference\":false,\"jni\":false,\"authority\":false}"<<std::endl;
  return 0;
 }catch(const std::exception& e){std::cerr<<"HOLD: "<<e.what()<<std::endl;return 1;}
}
