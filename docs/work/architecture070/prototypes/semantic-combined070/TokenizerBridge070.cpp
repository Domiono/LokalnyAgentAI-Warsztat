// JNI QA bridge: reuse exact standalone tokenizer implementation, no new normalization.
#include <jni.h>
#define main standalone_probe_main
#include "Probe070.cpp"
#undef main
#include <memory>
#include <limits>
static std::string bytes(JNIEnv* e,jbyteArray a,size_t cap){
 if(!a)throw std::runtime_error("null bytes");
 auto n=e->GetArrayLength(a);if(n<0||static_cast<size_t>(n)>cap)throw std::runtime_error("byte bound");
 std::string s(static_cast<size_t>(n),'\0');
 if(n)e->GetByteArrayRegion(a,0,n,reinterpret_cast<jbyte*>(s.data()));
 if(e->ExceptionCheck())throw std::runtime_error("byte read");
 return s;
}
static void fail(JNIEnv* e,const char* msg){if(!e->ExceptionCheck()){auto c=e->FindClass("java/io/IOException");if(c)e->ThrowNew(c,msg);}}
extern "C" JNIEXPORT jlong JNICALL Java_bob_qa_combined070_CombinedProbe070_nativeOpen(JNIEnv* e,jclass,jbyteArray path){
 try{
  auto p=bytes(e,path,2048);if(p.empty()||p.find('\0')!=std::string::npos)throw std::runtime_error("invalid path");
  auto sp=std::make_unique<sentencepiece::SentencePieceProcessor>();
  if(!sp->Load(p).ok()||sp->GetPieceSize()!=250000||sp->unk_id()!=0||sp->IdToPiece(1)!="<s>"||sp->IdToPiece(2)!="</s>")throw std::runtime_error("tokenizer layout");
  return reinterpret_cast<jlong>(sp.release());
 }catch(const std::exception& x){fail(e,x.what());return 0;}
}
extern "C" JNIEXPORT jobjectArray JNICALL Java_bob_qa_combined070_CombinedProbe070_nativeEncode(JNIEnv* e,jclass,jlong handle,jobjectArray batch){
 try{
  auto* sp=reinterpret_cast<sentencepiece::SentencePieceProcessor*>(handle);if(!sp||!batch)throw std::runtime_error("tokenizer handle");
  jsize n=e->GetArrayLength(batch);if(n<1||n>4)throw std::runtime_error("batch bound");
  std::vector<V> actual;size_t width=0;
  for(jsize i=0;i<n;i++){auto a=reinterpret_cast<jbyteArray>(e->GetObjectArrayElement(batch,i));auto s=bytes(e,a,8192);e->DeleteLocalRef(a);auto x=encode(*sp,s);width=std::max(width,x.size());actual.push_back(std::move(x));}
  if(!width||width>128)throw std::runtime_error("token width");
  auto cls=e->FindClass("[I");if(!cls)return nullptr;auto result=e->NewObjectArray(n,cls,nullptr);if(!result)return nullptr;
  for(jsize i=0;i<n;i++){
   auto& x=actual[i];std::vector<jint> row(3*width,0);
   for(size_t j=0;j<width;j++){row[j]=j<x.size()?x[j]:1;row[width+j]=j<x.size()?1:0;}
   auto arr=e->NewIntArray(static_cast<jsize>(row.size()));if(!arr)return nullptr;e->SetIntArrayRegion(arr,0,static_cast<jsize>(row.size()),row.data());e->SetObjectArrayElement(result,i,arr);e->DeleteLocalRef(arr);if(e->ExceptionCheck())return nullptr;
  }
  return result;
 }catch(const std::exception& x){fail(e,x.what());return nullptr;}
}
extern "C" JNIEXPORT void JNICALL Java_bob_qa_combined070_CombinedProbe070_nativeClose(JNIEnv*,jclass,jlong handle){delete reinterpret_cast<sentencepiece::SentencePieceProcessor*>(handle);}
