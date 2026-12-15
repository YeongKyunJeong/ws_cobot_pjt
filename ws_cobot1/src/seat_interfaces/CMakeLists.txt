cmake_minimum_required(VERSION 3.8)
project(seat_interfaces)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
# 기준 문서: docs/D-1 통합 계약서(팀원별).docx 부록. 바꾸려면 PM 승인 후 전원 다시 빌드.
find_package(rosidl_default_generators REQUIRED)
find_package(builtin_interfaces REQUIRED)
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/Mark.msg"
  "msg/CellState.msg"
  "msg/Alarm.msg"
  "msg/MeasurePoint.msg"
  "msg/InspectionResult.msg"
  "msg/Heatmap.msg"
  "srv/Evaluate.srv"
  "action/Load.action"
  "action/Scan.action"
  "action/Mark.action"
  "action/Unload.action"
  "action/Home.action"
  DEPENDENCIES builtin_interfaces
)
ament_export_dependencies(rosidl_default_runtime)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # comment the line when a copyright and license is added to all source files
  set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # comment the line when this package is in a git repo and when
  # a copyright and license is added to all source files
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
