cmake_minimum_required(VERSION 3.25)
project(ReFrozenIOS LANGUAGES C CXX OBJCXX)
if(NOT CMAKE_SYSTEM_NAME STREQUAL "iOS" OR NOT CMAKE_OSX_ARCHITECTURES STREQUAL "arm64")
  message(FATAL_ERROR "This target requires the iPhoneOS arm64 toolchain")
endif()
get_filename_component(REFROZEN_ROOT "${CMAKE_CURRENT_LIST_DIR}/../../.." ABSOLUTE)
set(X86RECOMP_DIR "${REFROZEN_ROOT}/tools/x86recomp" CACHE PATH "Pinned patched runtime")
set(REFROZEN_GENERATED "${REFROZEN_ROOT}/game/generated/ios-126a" CACHE PATH "Owner-generated game")
set(REFROZEN_DYNAMIC_MODULE OFF CACHE BOOL "Precompiled game only" FORCE)
set(RECOMP_LIBRARY_TYPE STATIC CACHE STRING "iOS static runtime" FORCE)
set(RECOMP_BUILD_HOST_TOOLS OFF CACHE BOOL "Host tools built on Mac separately" FORCE)
set(RECOMP_BUILD_TESTS OFF CACHE BOOL "Host tests are not target executables" FORCE)
set(CMAKE_INTERPROCEDURAL_OPTIMIZATION OFF)
add_subdirectory("${X86RECOMP_DIR}" runtime)
if(NOT FFMPEG_FOUND)
  message(FATAL_ERROR "iPhoneOS FFmpeg libraries are required; audio/video cannot be stubbed")
endif()
recomp_add_lifted(war3_lifted "${REFROZEN_GENERATED}")
if(NOT TARGET war3_lifted)
  message(FATAL_ERROR "Generate owner game code with the pinned host lifter first")
endif()
add_library(refrozen_game_main OBJECT "${REFROZEN_ROOT}/src/main.cpp")
target_compile_definitions(refrozen_game_main PRIVATE REFROZEN_IOS=1 main=rf_game_main REFROZEN_DEFAULT_GAME_DIR="")
target_compile_features(refrozen_game_main PRIVATE cxx_std_20)
target_include_directories(refrozen_game_main PRIVATE "${X86RECOMP_DIR}/src" "${CMAKE_CURRENT_SOURCE_DIR}")
add_executable(ReFrozenIOS MACOSX_BUNDLE Entry.mm TouchControls.mm HudPresentation.cpp PortraitLayout.cpp CameraFollow.cpp CommandPopup.cpp CommandPopupCamera.cpp HudViewport.cpp TouchGameQueue.cpp TouchGameTarget.cpp TouchTextBridge.cpp TouchCancel.cpp GameCheatBridge.cpp GameImportUI.mm $<TARGET_OBJECTS:refrozen_game_main>
  $<TARGET_OBJECTS:war3_lifted>)
target_sources(ReFrozenIOS PRIVATE Diagnostics.mm)
set_source_files_properties(TouchControls.mm GameImportUI.mm Diagnostics.mm PROPERTIES COMPILE_OPTIONS "-fobjc-arc")
set(_stamp "${CMAKE_CURRENT_BINARY_DIR}/compiled-inputs.json")
if(NOT EXISTS "${_stamp}")
  message(FATAL_ERROR "Run scripts/ios/stamp_game_inputs.py before configuring")
endif()
target_sources(ReFrozenIOS PRIVATE "${_stamp}" "LauncherArt/frozen-citadel.png")
set_source_files_properties("LauncherArt/frozen-citadel.png" PROPERTIES MACOSX_PACKAGE_LOCATION Resources)
set_source_files_properties("${_stamp}" PROPERTIES MACOSX_PACKAGE_LOCATION Resources)
set(_launcher_icons "LauncherArt/AppIcon60x60@2x.png" "LauncherArt/AppIcon60x60@3x.png" "LauncherArt/AppIcon76x76@2x.png" "LauncherArt/AppIcon83.5x83.5@2x.png")
target_sources(ReFrozenIOS PRIVATE ${_launcher_icons})
set_source_files_properties(${_launcher_icons} PROPERTIES MACOSX_PACKAGE_LOCATION Resources)
# Original racial touch art: distinct iOS resources, never host/game assets.
set(_touch_art "Art/TouchBadgesHuman-v2.png" "Art/TouchBadgesOrc-v2.png"
  "Art/TouchBadgesNightElf-v2.png" "Art/TouchBadgesUndead-v2.png" "Art/TouchChrome-v3.png")
target_sources(ReFrozenIOS PRIVATE ${_touch_art})
set_source_files_properties(${_touch_art} PROPERTIES MACOSX_PACKAGE_LOCATION "Resources/TouchArt")
# Keep offline originals in their own bundle directory; no network required.
file(GLOB _launcher_legal CONFIGURE_DEPENDS "LauncherLegal/*.txt" "LauncherLegal/*.json")
target_sources(ReFrozenIOS PRIVATE ${_launcher_legal})
set_source_files_properties(${_launcher_legal} PROPERTIES MACOSX_PACKAGE_LOCATION "Resources/LauncherLegal")
target_include_directories(ReFrozenIOS PRIVATE "${X86RECOMP_DIR}/src")
target_compile_features(ReFrozenIOS PRIVATE cxx_std_20)
# A registry-only translation unit has no ordinary undefined symbol. Keep
# every HLE module and core registrar; generated table objects are direct inputs.
set(_hle recomp_runtime recomp_opengl recomp_dsound recomp_mss32 recomp_bink
  recomp_dbghelp recomp_dinput8 recomp_xinput recomp_d3d7 recomp_d3d9)
target_link_libraries(ReFrozenIOS PRIVATE ${_hle} z "-framework UIKit" "-framework QuartzCore" "-framework Foundation" "-framework GameController" "-framework UniformTypeIdentifiers")
string(JOIN "," _hle_override ${_hle})
set_property(TARGET ReFrozenIOS PROPERTY LINK_LIBRARY_OVERRIDE "WHOLE_ARCHIVE,${_hle_override}")
target_link_options(ReFrozenIOS PRIVATE "LINKER:-map,${CMAKE_CURRENT_BINARY_DIR}/ReFrozenIOS.linkmap")
set_target_properties(ReFrozenIOS PROPERTIES
  MACOSX_BUNDLE_INFO_PLIST "${CMAKE_CURRENT_SOURCE_DIR}/Info.plist"
  MACOSX_BUNDLE_GUI_IDENTIFIER org.refrozen.local.kevin.game
  MACOSX_BUNDLE_BUNDLE_NAME ReFrozenIOS
  MACOSX_BUNDLE_BUNDLE_VERSION 1
  MACOSX_BUNDLE_SHORT_VERSION_STRING 0.1.0
  XCODE_ATTRIBUTE_CODE_SIGNING_ALLOWED NO)
