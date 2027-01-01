#pragma once
#include <cerrno>
#include <cstdint>
#include <cstring>
#include <sys/stat.h>
#include <unistd.h>
#include <fcntl.h>
namespace bob_scope {
constexpr char MODEL[]="model.gguf";
constexpr char OUT[]="result.rgb";
constexpr char OUT_TMP[]="result.rgb.tmp";
constexpr uint8_t EMPTY_GGUF[24]={'G','G','U','F',3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0};
inline bool absent(int dir,const char* name) {
    struct stat s{};return fstatat(dir,name,&s,AT_SYMLINK_NOFOLLOW)<0 && errno==ENOENT;
}
inline bool private_dir(int dir) {
    struct stat s{};
    return fstat(dir,&s)==0 && S_ISDIR(s.st_mode) && s.st_uid==getuid() && (s.st_mode&077)==0;
}
inline bool fixture_bytes(int fd) {
    struct stat s{};uint8_t b[sizeof EMPTY_GGUF];
    if(fstat(fd,&s)!=0 || !S_ISREG(s.st_mode) || s.st_uid!=getuid() || s.st_nlink!=1 || s.st_size!=(off_t)sizeof EMPTY_GGUF || (s.st_mode&077)!=0)return false;
    ssize_t got=pread(fd,b,sizeof b,0);
    return got==(ssize_t)sizeof b && std::memcmp(b,EMPTY_GGUF,sizeof b)==0;
}
inline bool expected_model(int dir,bool empty) {
    if(!empty)return absent(dir,MODEL);
    int fd=openat(dir,MODEL,O_RDONLY|O_NOFOLLOW|O_CLOEXEC|O_NONBLOCK);
    if(fd<0)return false;
    bool ok=fixture_bytes(fd);close(fd);return ok;
}
}
