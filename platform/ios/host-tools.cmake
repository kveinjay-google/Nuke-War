cmake_minimum_required(VERSION 3.25)
project(reFrozenHostTools LANGUAGES C CXX)
if(CMAKE_CROSSCOMPILING OR NOT CMAKE_SYSTEM_NAME STREQUAL "Darwin")
  message(FATAL_ERROR "This entry point builds Mac host tools only")
endif()
get_filename_component(REFROZEN_ROOT "${CMAKE_CURRENT_LIST_DIR}/../.." ABSOLUTE)
set(X86RECOMP_DIR "${REFROZEN_ROOT}/tools/x86recomp" CACHE PATH "Pinned patched recompiler")
include(FetchContent)
add_library(recomp_image STATIC
  "${X86RECOMP_DIR}/src/runtime/guest_memory.cpp"
  "${X86RECOMP_DIR}/src/runtime/pe_image.cpp"
  "${X86RECOMP_DIR}/src/runtime/log.cpp")
target_include_directories(recomp_image PUBLIC "${X86RECOMP_DIR}/src")
target_compile_features(recomp_image PUBLIC cxx_std_20)
add_subdirectory("${X86RECOMP_DIR}/tools/lifter" lifter)
