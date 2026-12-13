function(nukewar_selection_limit target generated)
  get_filename_component(root "${CMAKE_CURRENT_FUNCTION_LIST_DIR}/.." ABSOLUTE)
  find_program(selection_python python3 REQUIRED NO_CMAKE_FIND_ROOT_PATH)
  get_target_property(sources ${target} SOURCES)
  foreach(unit 063 064 079 094 182)
    set(input "${generated}/gen_game_${unit}.cpp")
    set(output "${CMAKE_CURRENT_BINARY_DIR}/selection/gen_game_${unit}.cpp")
    list(REMOVE_ITEM sources "${input}")
    add_custom_command(OUTPUT "${output}"
      COMMAND "${CMAKE_COMMAND}" -E make_directory "${CMAKE_CURRENT_BINARY_DIR}/selection"
      COMMAND "${selection_python}" "${root}/scripts/selection_limit.py" "${input}" "${output}"
      DEPENDS "${root}/scripts/selection_frames.tsv" "${input}" "${root}/scripts/selection_limit.py" VERBATIM)
    list(APPEND sources "${output}")
  endforeach()
  set_property(TARGET ${target} PROPERTY SOURCES "${sources}")
  target_sources(${target} PRIVATE "${root}/src/selection_limit.cpp")
endfunction()
