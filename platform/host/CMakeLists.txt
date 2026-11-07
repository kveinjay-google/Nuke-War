cmake_minimum_required(VERSION 3.25)
project(reFrozenHostTools LANGUAGES C CXX)
# Separate configure tree: no SDL, target runtime, shaders or iOS libraries.
include("${CMAKE_CURRENT_LIST_DIR}/../ios/host-tools.cmake")
