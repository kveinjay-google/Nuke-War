# Only the confirmed NetProvider whole-map reader. Other 8 MiB values are untouched.
function(nukewar_map_file_limit target generated)
  get_filename_component(root "${CMAKE_CURRENT_FUNCTION_LIST_DIR}/.." ABSOLUTE)
  find_program(map_limit_python python3 REQUIRED NO_CMAKE_FIND_ROOT_PATH)
  set(input "${generated}/gen_game_143.cpp")
  set(output "${CMAKE_CURRENT_BINARY_DIR}/map-limit/gen_game_143.cpp")
  get_target_property(sources ${target} SOURCES)
  list(REMOVE_ITEM sources "${input}")
  add_custom_command(OUTPUT "${output}"
    COMMAND "${map_limit_python}" "${root}/scripts/map_file_limit.py" "${input}" "${output}"
    DEPENDS "${input}" "${root}/scripts/map_file_limit.py" VERBATIM)
  list(APPEND sources "${output}")
  set_property(TARGET ${target} PROPERTY SOURCES "${sources}")
endfunction()
