# Build the map reader with the active SDK. Never link the host preparation tool.
include(FetchContent)
FetchContent_Declare(map_stormlib
  URL https://codeload.github.com/ladislav-zezula/StormLib/tar.gz/refs/tags/v9.40
  URL_HASH SHA256=f80b08bae168888702a4251312d6c2279f487673df611c2b5ef4f395e810c3b1
  DOWNLOAD_EXTRACT_TIMESTAMP TRUE)
block()
  set(CMAKE_POLICY_DEFAULT_CMP0077 NEW)
  set(BUILD_SHARED_LIBS OFF)
  set(STORM_SKIP_INSTALL ON)
  set(STORM_BUILD_TESTS OFF)
  set(WITH_LIBTOMCRYPT OFF)
  FetchContent_MakeAvailable(map_stormlib)
endblock()
  set(CMAKE_POLICY_DEFAULT_CMP0077 NEW)
