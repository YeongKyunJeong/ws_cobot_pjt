# generated from rosidl_cmake/cmake/rosidl_cmake_aggregate_target-extras.cmake.in

# Create a convenience aggregate target onrobot_rg_msgs::onrobot_rg_msgs
# that links all generated interface targets, so downstream packages can use
# a single modern CMake target name instead of ${onrobot_rg_msgs_TARGETS}.
if(onrobot_rg_msgs_TARGETS AND NOT TARGET onrobot_rg_msgs::onrobot_rg_msgs)
  add_library(onrobot_rg_msgs::onrobot_rg_msgs INTERFACE IMPORTED)
  set_target_properties(onrobot_rg_msgs::onrobot_rg_msgs PROPERTIES
    INTERFACE_LINK_LIBRARIES "${onrobot_rg_msgs_TARGETS}")
endif()
