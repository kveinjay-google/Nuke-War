cmake_minimum_required(VERSION 3.25)
project(ReFrozenDemangle LANGUAGES CXX)
set(RF_LLVM_SOURCE "" CACHE PATH "LLVM 23.1.4 source subset")
if(NOT EXISTS "${RF_LLVM_SOURCE}/source-manifest.json")
  message(FATAL_ERROR "Fetch and verify the pinned Demangle source subset first")
endif()
set(_lib "${RF_LLVM_SOURCE}/llvm/lib/Demangle")
add_library(LLVMDemangle STATIC
  "${_lib}/DLangDemangle.cpp" "${_lib}/Demangle.cpp" "${_lib}/ItaniumDemangle.cpp"
  "${_lib}/MicrosoftDemangle.cpp" "${_lib}/MicrosoftDemangleNodes.cpp" "${_lib}/RustDemangle.cpp")
target_compile_features(LLVMDemangle PUBLIC cxx_std_17)
# The static subset does not enable LLVM export annotations (release recipe).
file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/include/llvm/Config/llvm-config.h"
  "/* Static Demangle subset: LLVM_ENABLE_LLVM_EXPORT_ANNOTATIONS unset. */\n")
target_include_directories(LLVMDemangle PRIVATE "${RF_LLVM_SOURCE}/llvm/include"
  "${CMAKE_CURRENT_BINARY_DIR}/include")
install(TARGETS LLVMDemangle ARCHIVE DESTINATION lib)
install(DIRECTORY "${RF_LLVM_SOURCE}/llvm/include/llvm/Demangle" DESTINATION include/llvm)
install(FILES "${CMAKE_CURRENT_BINARY_DIR}/include/llvm/Config/llvm-config.h" DESTINATION include/llvm/Config)
install(FILES "${RF_LLVM_SOURCE}/llvm/LICENSE.TXT" DESTINATION licenses/LLVM)
