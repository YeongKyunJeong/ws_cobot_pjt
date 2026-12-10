# generated from rosidl_cmake/cmake/rosidl_cmake_aggregate_target-extras.cmake.in

# Create a convenience aggregate target dsr_msgs2::dsr_msgs2
# that links all generated interface targets, so downstream packages can use
# a single modern CMake target name instead of ${dsr_msgs2_TARGETS}.
if(dsr_msgs2_TARGETS AND NOT TARGET dsr_msgs2::dsr_msgs2)
  add_library(dsr_msgs2::dsr_msgs2 INTERFACE IMPORTED)
  set_target_properties(dsr_msgs2::dsr_msgs2 PROPERTIES
    INTERFACE_LINK_LIBRARIES "${dsr_msgs2_TARGETS}")
endif()
