cmake_minimum_required(VERSION 3.22)
project(bob_diffusion_probe LANGUAGES C CXX)
if(NOT DEFINED SD_SOURCE OR NOT EXISTS "${SD_SOURCE}/include/stable-diffusion.h")
 message(FATAL_ERROR "Exact audited sd.cpp source required")
endif()
# No example CLI/server, frontend, model downloads, codecs or RPC; synthetic probe only.
set(SD_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(SD_WEBP OFF CACHE BOOL "" FORCE)
set(SD_WEBM OFF CACHE BOOL "" FORCE)
set(SD_USE_SYSTEM_WEBP OFF CACHE BOOL "" FORCE)
set(SD_USE_SYSTEM_WEBM OFF CACHE BOOL "" FORCE)
set(SD_BUILD_SHARED_LIBS OFF CACHE BOOL "" FORCE)
set(SD_BUILD_SHARED_GGML_LIB OFF CACHE BOOL "" FORCE)
set(SD_USE_SYSTEM_GGML OFF CACHE BOOL "" FORCE)
set(SD_USE_UPSTREAM_GGML OFF CACHE BOOL "" FORCE)
set(SD_RPC OFF CACHE BOOL "" FORCE)
set(GGML_RPC OFF CACHE BOOL "" FORCE)
set(SD_OPENCL OFF CACHE BOOL "" FORCE)
set(GGML_OPENCL OFF CACHE BOOL "" FORCE)
set(SD_CUDA OFF CACHE BOOL "" FORCE)
set(GGML_CUDA OFF CACHE BOOL "" FORCE)
set(SD_VULKAN OFF CACHE BOOL "" FORCE)
set(GGML_VULKAN OFF CACHE BOOL "" FORCE)
set(SD_HIPBLAS OFF CACHE BOOL "" FORCE)
set(GGML_HIP OFF CACHE BOOL "" FORCE)
set(SD_METAL OFF CACHE BOOL "" FORCE)
set(GGML_METAL OFF CACHE BOOL "" FORCE)
set(SD_SYCL OFF CACHE BOOL "" FORCE)
set(GGML_SYCL OFF CACHE BOOL "" FORCE)
set(GGML_CPU ON CACHE BOOL "" FORCE)
set(SD_MUSA OFF CACHE BOOL "" FORCE)
set(GGML_MUSA OFF CACHE BOOL "" FORCE)
set(GGML_WEBGPU OFF CACHE BOOL "" FORCE)
set(GGML_OPENVINO OFF CACHE BOOL "" FORCE)
set(GGML_HEXAGON OFF CACHE BOOL "" FORCE)
set(GGML_OPENMP OFF CACHE BOOL "" FORCE)
set(GGML_OPENMP_FETCH OFF CACHE BOOL "" FORCE)
set(GGML_BLAS OFF CACHE BOOL "" FORCE)
set(GGML_NATIVE OFF CACHE BOOL "" FORCE)
set(GGML_CPU_KLEIDIAI OFF CACHE BOOL "" FORCE)
set(GGML_BACKEND_DL OFF CACHE BOOL "" FORCE)
set(GGML_CPU_ALL_VARIANTS OFF CACHE BOOL "" FORCE)
set(GGML_BUILD_TESTS OFF CACHE BOOL "" FORCE)
set(GGML_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(BUILD_SHARED_LIBS OFF CACHE BOOL "" FORCE)
set(FETCHCONTENT_FULLY_DISCONNECTED ON CACHE BOOL "" FORCE)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
# Official NDK r30 default legacy toolchain intentionally sets CMAKE_SYSTEM_VERSION=1.
# Check the actual effective ABI/API/target and compiler predefines, not this sentinel as API.
message(STATUS "Bob NDK target: ANDROID=${ANDROID}; cross=${CMAKE_CROSSCOMPILING}; system=${CMAKE_SYSTEM_NAME}; system_version=${CMAKE_SYSTEM_VERSION}; ABI=${ANDROID_ABI}; CMake_ABI=${CMAKE_ANDROID_ARCH_ABI}; platform=${ANDROID_PLATFORM}; level=${ANDROID_PLATFORM_LEVEL}; processor=${CMAKE_SYSTEM_PROCESSOR}; triple=${ANDROID_LLVM_TRIPLE}; C=${CMAKE_C_COMPILER_TARGET}; CXX=${CMAKE_CXX_COMPILER_TARGET}; legacy=${ANDROID_USE_LEGACY_TOOLCHAIN_FILE}")
if(NOT ANDROID OR NOT CMAKE_CROSSCOMPILING OR NOT CMAKE_SYSTEM_NAME STREQUAL "Android"
   OR NOT ANDROID_USE_LEGACY_TOOLCHAIN_FILE
   OR NOT CMAKE_SYSTEM_VERSION STREQUAL "1"
   OR NOT ANDROID_ABI STREQUAL "arm64-v8a"
   OR NOT CMAKE_ANDROID_ARCH_ABI STREQUAL "arm64-v8a"
   OR NOT ANDROID_PLATFORM STREQUAL "android-28"
   OR NOT ANDROID_PLATFORM_LEVEL STREQUAL "28"
   OR NOT CMAKE_SYSTEM_PROCESSOR STREQUAL "aarch64"
   OR NOT ANDROID_LLVM_TRIPLE STREQUAL "aarch64-none-linux-android28"
   OR NOT CMAKE_C_COMPILER_TARGET STREQUAL "aarch64-none-linux-android28"
   OR NOT CMAKE_CXX_COMPILER_TARGET STREQUAL "aarch64-none-linux-android28"
   OR NOT CMAKE_C_COMPILER_ID STREQUAL "Clang"
   OR NOT CMAKE_CXX_COMPILER_ID STREQUAL "Clang")
 message(FATAL_ERROR "Unexpected effective Android ABI/API/compiler target")
endif()
# Compile, never run, both actual C and C++ target sources before building the library.
include(CheckCSourceCompiles)
include(CheckCXXSourceCompiles)
set(_saved_try_type "${CMAKE_TRY_COMPILE_TARGET_TYPE}")
set(CMAKE_TRY_COMPILE_TARGET_TYPE STATIC_LIBRARY)
unset(BOB_ANDROID_C_API28 CACHE)
unset(BOB_ANDROID_CXX_API28 CACHE)
set(_guard "${CMAKE_CURRENT_SOURCE_DIR}/android_target_guard.h")
check_c_source_compiles("#include \"${_guard}\"
int bob_target(void) { return __ANDROID_API__; }" BOB_ANDROID_C_API28)
check_cxx_source_compiles("#include \"${_guard}\"
int bob_target() { return __ANDROID_API__; }" BOB_ANDROID_CXX_API28)
if(_saved_try_type STREQUAL "")
 unset(CMAKE_TRY_COMPILE_TARGET_TYPE)
else()
 set(CMAKE_TRY_COMPILE_TARGET_TYPE "${_saved_try_type}")
endif()
if(NOT BOB_ANDROID_C_API28 OR NOT BOB_ANDROID_CXX_API28)
 message(FATAL_ERROR "Actual Android ARM64 API28 compiler predefines failed")
endif()
message(STATUS "PASS actual C/CXX compile-time Android ARM64 API28 macros (no execution)")
# Enforce the same predefines on all actual C/C++ translation units, not only try_compile.
add_compile_options("$<$<COMPILE_LANGUAGE:C,CXX>:SHELL:-include ${_guard}>")
# Final independent ELF verifier still mandatory; r28+ supports 16 KiB.
add_link_options("-Wl,-z,max-page-size=16384" "-Wl,-z,common-page-size=16384")
set(GGML_CPU_ARM_ARCH "armv8-a" CACHE STRING "" FORCE)
add_subdirectory("${SD_SOURCE}" sdcpp)
add_executable(bob-sd-probe probe.cpp)
target_compile_features(bob-sd-probe PRIVATE cxx_std_17)
target_link_libraries(bob-sd-probe PRIVATE stable-diffusion)

