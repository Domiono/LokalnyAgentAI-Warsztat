#ifndef BOB_ANDROID_TARGET_GUARD
#define BOB_ANDROID_TARGET_GUARD
/* Clang target predefines: no manually supplied architecture/API flags allowed. */
#if !defined(__clang__) || !defined(__ANDROID__)
#error "Bob requires Clang Android target"
#endif
#ifdef BOB_WORKER_QA_X64
#if !defined(__x86_64__) || defined(__aarch64__) || !defined(__ANDROID_API__) || __ANDROID_API__ != 35 || !defined(__ANDROID_MIN_SDK_VERSION__) || __ANDROID_MIN_SDK_VERSION__ != 35
#error "Bob requires actual Android x86_64 emulator API35"
#endif
#else
#if !defined(__aarch64__) || defined(__x86_64__) || !defined(__ANDROID_API__) || __ANDROID_API__ != 28 || !defined(__ANDROID_MIN_SDK_VERSION__) || __ANDROID_MIN_SDK_VERSION__ != 28
#error "Bob requires actual Android ARM64 API28"
#endif
#endif
#if !defined(__LP64__) || !defined(__SIZEOF_POINTER__) || __SIZEOF_POINTER__ != 8
#error "Bob requires 64-bit pointer ABI"
#endif
#if !defined(__BYTE_ORDER__) || !defined(__ORDER_LITTLE_ENDIAN__) || __BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__
#error "Bob requires little endian target"
#endif
#endif
