// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/RobotState.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/robot_state__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__RobotState__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xbe, 0xbf, 0x94, 0xe8, 0xe4, 0x85, 0x87, 0xcc,
      0x54, 0x28, 0xf9, 0x1a, 0x2d, 0x5c, 0xb4, 0x15,
      0xf5, 0xc9, 0x38, 0x7e, 0xd2, 0xae, 0x12, 0x83,
      0x08, 0xb2, 0x81, 0x81, 0x61, 0x15, 0x21, 0xb7,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types
#include "std_msgs/msg/detail/multi_array_dimension__functions.h"
#include "dsr_msgs2/msg/detail/modbus_state__functions.h"
#include "std_msgs/msg/detail/float64_multi_array__functions.h"
#include "std_msgs/msg/detail/multi_array_layout__functions.h"

// Hashes for external referenced types
#ifndef NDEBUG
static const rosidl_type_hash_t dsr_msgs2__msg__ModbusState__EXPECTED_HASH = {1, {
    0xe2, 0x01, 0xc6, 0xda, 0x1f, 0x61, 0x7a, 0x18,
    0xc7, 0x9d, 0x39, 0x03, 0x16, 0xbe, 0x02, 0x53,
    0xa7, 0xe4, 0x1a, 0xfc, 0xa3, 0xd4, 0x53, 0xc0,
    0xca, 0x84, 0x34, 0xc1, 0x36, 0xbf, 0x4d, 0x3d,
  }};
static const rosidl_type_hash_t std_msgs__msg__Float64MultiArray__EXPECTED_HASH = {1, {
    0x10, 0x25, 0xdd, 0xc6, 0xb9, 0x55, 0x2d, 0x19,
    0x1f, 0x89, 0xef, 0x1a, 0x8d, 0x2f, 0x60, 0xf3,
    0xd3, 0x73, 0xe2, 0x8b, 0x28, 0x3d, 0x88, 0x91,
    0xdd, 0xcc, 0x97, 0x4e, 0x8c, 0x55, 0x39, 0x7f,
  }};
static const rosidl_type_hash_t std_msgs__msg__MultiArrayDimension__EXPECTED_HASH = {1, {
    0x5e, 0x77, 0x3a, 0x60, 0xa4, 0xc7, 0xfc, 0x8a,
    0x54, 0x98, 0x5f, 0x30, 0x7c, 0x78, 0x37, 0xaa,
    0x29, 0x94, 0x25, 0x2a, 0x12, 0x6c, 0x30, 0x19,
    0x57, 0xa2, 0x4e, 0x31, 0x28, 0x2c, 0x9c, 0xbe,
  }};
static const rosidl_type_hash_t std_msgs__msg__MultiArrayLayout__EXPECTED_HASH = {1, {
    0x4c, 0x66, 0xe6, 0xf7, 0x8e, 0x74, 0x0a, 0xc1,
    0x03, 0xa9, 0x4c, 0xf6, 0x32, 0x59, 0xf9, 0x68,
    0xe4, 0x8c, 0x61, 0x7e, 0x76, 0x99, 0xe8, 0x29,
    0xb6, 0x3c, 0x21, 0xa5, 0xcb, 0x50, 0xda, 0xc6,
  }};
#endif

static char dsr_msgs2__msg__RobotState__TYPE_NAME[] = "dsr_msgs2/msg/RobotState";
static char dsr_msgs2__msg__ModbusState__TYPE_NAME[] = "dsr_msgs2/msg/ModbusState";
static char std_msgs__msg__Float64MultiArray__TYPE_NAME[] = "std_msgs/msg/Float64MultiArray";
static char std_msgs__msg__MultiArrayDimension__TYPE_NAME[] = "std_msgs/msg/MultiArrayDimension";
static char std_msgs__msg__MultiArrayLayout__TYPE_NAME[] = "std_msgs/msg/MultiArrayLayout";

// Define type names, field names, and default values
static char dsr_msgs2__msg__RobotState__FIELD_NAME__robot_state[] = "robot_state";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__robot_state_str[] = "robot_state_str";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__actual_mode[] = "actual_mode";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__actual_space[] = "actual_space";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__current_posj[] = "current_posj";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__current_velj[] = "current_velj";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__joint_abs[] = "joint_abs";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__joint_err[] = "joint_err";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__target_posj[] = "target_posj";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__target_velj[] = "target_velj";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__current_posx[] = "current_posx";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__current_tool_posx[] = "current_tool_posx";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__current_velx[] = "current_velx";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__task_err[] = "task_err";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__target_velx[] = "target_velx";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__target_posx[] = "target_posx";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__dynamic_tor[] = "dynamic_tor";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__actual_jts[] = "actual_jts";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__actual_ejt[] = "actual_ejt";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__actual_ett[] = "actual_ett";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__actual_bk[] = "actual_bk";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__actual_mc[] = "actual_mc";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__actual_mt[] = "actual_mt";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__solution_space[] = "solution_space";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__sync_time[] = "sync_time";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__actual_bt[] = "actual_bt";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__rotation_matrix[] = "rotation_matrix";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__ctrlbox_digital_input[] = "ctrlbox_digital_input";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__ctrlbox_digital_output[] = "ctrlbox_digital_output";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__flange_digital_input[] = "flange_digital_input";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__flange_digital_output[] = "flange_digital_output";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__modbus_state[] = "modbus_state";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__access_control[] = "access_control";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__homming_completed[] = "homming_completed";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__tp_initialized[] = "tp_initialized";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__mastering_need[] = "mastering_need";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__drl_stopped[] = "drl_stopped";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__disconnected[] = "disconnected";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_actual_w2b[] = "f_actual_w2b";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_current_pos_world[] = "f_current_pos_world";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_current_vel_world[] = "f_current_vel_world";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_world_ext_target_torque[] = "f_world_ext_target_torque";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_target_pos_world[] = "f_target_pos_world";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_target_vel_world[] = "f_target_vel_world";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_rotation_matrix_world[] = "f_rotation_matrix_world";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__i_actual_user_coord_num[] = "i_actual_user_coord_num";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__i_coord_ref[] = "i_coord_ref";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_current_pos_user[] = "f_current_pos_user";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_current_vel_user[] = "f_current_vel_user";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_user_ext_task_torque[] = "f_user_ext_task_torque";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_target_pos_user[] = "f_target_pos_user";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_target_vel_user[] = "f_target_vel_user";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_rotation_matrix_user[] = "f_rotation_matrix_user";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_actual_analog_input[] = "f_actual_analog_input";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__b_actual_switch_input[] = "b_actual_switch_input";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__b_actual_safety_input[] = "b_actual_safety_input";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__i_actual_analog_input_type[] = "i_actual_analog_input_type";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__f_target_analog_output[] = "f_target_analog_output";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__i_target_analog_output_type[] = "i_target_analog_output_type";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__b_actual_encorder_strove_signal[] = "b_actual_encorder_strove_signal";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__i_actual_encorder_raw_data[] = "i_actual_encorder_raw_data";
static char dsr_msgs2__msg__RobotState__FIELD_NAME__b_actual_encorder_reset_signal[] = "b_actual_encorder_reset_signal";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__RobotState__FIELDS[] = {
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__robot_state, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__robot_state_str, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_STRING,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__actual_mode, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__actual_space, 12, 12},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__current_posj, 12, 12},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__current_velj, 12, 12},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__joint_abs, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__joint_err, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__target_posj, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__target_velj, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__current_posx, 12, 12},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__current_tool_posx, 17, 17},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__current_velx, 12, 12},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__task_err, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__target_velx, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__target_posx, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__dynamic_tor, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__actual_jts, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__actual_ejt, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__actual_ett, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__actual_bk, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__actual_mc, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__actual_mt, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__solution_space, 14, 14},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__sync_time, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__actual_bt, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8_ARRAY,
      5,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__rotation_matrix, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_UNBOUNDED_SEQUENCE,
      0,
      0,
      {std_msgs__msg__Float64MultiArray__TYPE_NAME, 30, 30},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__ctrlbox_digital_input, 21, 21},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8_ARRAY,
      16,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__ctrlbox_digital_output, 22, 22},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8_ARRAY,
      16,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__flange_digital_input, 20, 20},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__flange_digital_output, 21, 21},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__modbus_state, 12, 12},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_UNBOUNDED_SEQUENCE,
      0,
      0,
      {dsr_msgs2__msg__ModbusState__TYPE_NAME, 25, 25},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__access_control, 14, 14},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__homming_completed, 17, 17},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__tp_initialized, 14, 14},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__mastering_need, 14, 14},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__drl_stopped, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__disconnected, 12, 12},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_actual_w2b, 12, 12},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_current_pos_world, 19, 19},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_UNBOUNDED_SEQUENCE,
      0,
      0,
      {std_msgs__msg__Float64MultiArray__TYPE_NAME, 30, 30},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_current_vel_world, 19, 19},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_world_ext_target_torque, 25, 25},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_target_pos_world, 18, 18},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_target_vel_world, 18, 18},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_rotation_matrix_world, 23, 23},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_UNBOUNDED_SEQUENCE,
      0,
      0,
      {std_msgs__msg__Float64MultiArray__TYPE_NAME, 30, 30},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__i_actual_user_coord_num, 23, 23},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__i_coord_ref, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_current_pos_user, 18, 18},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_UNBOUNDED_SEQUENCE,
      0,
      0,
      {std_msgs__msg__Float64MultiArray__TYPE_NAME, 30, 30},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_current_vel_user, 18, 18},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_user_ext_task_torque, 22, 22},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_target_pos_user, 17, 17},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_target_vel_user, 17, 17},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_rotation_matrix_user, 22, 22},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_UNBOUNDED_SEQUENCE,
      0,
      0,
      {std_msgs__msg__Float64MultiArray__TYPE_NAME, 30, 30},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_actual_analog_input, 21, 21},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__b_actual_switch_input, 21, 21},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN_ARRAY,
      3,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__b_actual_safety_input, 21, 21},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__i_actual_analog_input_type, 26, 26},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__f_target_analog_output, 22, 22},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__i_target_analog_output_type, 27, 27},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__b_actual_encorder_strove_signal, 31, 31},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__i_actual_encorder_raw_data, 26, 26},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotState__FIELD_NAME__b_actual_encorder_reset_signal, 30, 30},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__msg__RobotState__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {dsr_msgs2__msg__ModbusState__TYPE_NAME, 25, 25},
    {NULL, 0, 0},
  },
  {
    {std_msgs__msg__Float64MultiArray__TYPE_NAME, 30, 30},
    {NULL, 0, 0},
  },
  {
    {std_msgs__msg__MultiArrayDimension__TYPE_NAME, 32, 32},
    {NULL, 0, 0},
  },
  {
    {std_msgs__msg__MultiArrayLayout__TYPE_NAME, 29, 29},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__msg__RobotState__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__RobotState__TYPE_NAME, 24, 24},
      {dsr_msgs2__msg__RobotState__FIELDS, 62, 62},
    },
    {dsr_msgs2__msg__RobotState__REFERENCED_TYPE_DESCRIPTIONS, 4, 4},
  };
  if (!constructed) {
    assert(0 == memcmp(&dsr_msgs2__msg__ModbusState__EXPECTED_HASH, dsr_msgs2__msg__ModbusState__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = dsr_msgs2__msg__ModbusState__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&std_msgs__msg__Float64MultiArray__EXPECTED_HASH, std_msgs__msg__Float64MultiArray__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[1].fields = std_msgs__msg__Float64MultiArray__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&std_msgs__msg__MultiArrayDimension__EXPECTED_HASH, std_msgs__msg__MultiArrayDimension__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[2].fields = std_msgs__msg__MultiArrayDimension__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&std_msgs__msg__MultiArrayLayout__EXPECTED_HASH, std_msgs__msg__MultiArrayLayout__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[3].fields = std_msgs__msg__MultiArrayLayout__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "#____________________________________________________________________________________________\n"
  "# state of robot\n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "int32       robot_state             # 0 : STATE_INITIALIZING,   1 : STATE_STANDBY,   2 : STATE_MOVING,    3 : STATE_SAFE_OFF\n"
  "                                    # 4 : STATE_TEACHING,       5 : STATE_SAFE_STOP, 6 : STATE_EMERGENCY_STOP,\n"
  "                                    # 7 : STATE_EMERGENCY_STOP, 8 : STATE_HOMMING,   9 : STATE_RECOVERY,  10: STATE_SAFE_STOP2,     \n"
  "                                    # 11: STATE_SAFE_OFF2,      12: STATE_RESERVED1, 13: STATE_RESERVED2, 14: STATE_RESERVED3,\n"
  "                                    # 15: STATE_NOT_READY       16: STATE_LAST\n"
  "string      robot_state_str         # Convert robot_state id to string\n"
  "\n"
  "int8        actual_mode             # position control: 0, torque control: 1\n"
  "int8        actual_space            # joint space: 0, task space: 1\n"
  "\n"
  "float64[6]  current_posj            # current joint angle list [degree] \n"
  "float64[6]  current_velj            # current joint velocity list []\n"
  "float64[6]  joint_abs               # Position Actual Value in ABS\n"
  "float64[6]  joint_err               # Joint Error\n"
  "float64[6]  target_posj             # target joint angle list [degree] \n"
  "float64[6]  target_velj             # target joint velocity list []\n"
  "\n"
  "float64[6]  current_posx            # current task angle list []\n"
  "float64[6]  current_tool_posx       # current task tool angle list []\n"
  "float64[6]  current_velx            # current task velocity list []\n"
  "float64[6]  task_err                # Task Error\n"
  "float64[6]  target_velx             # target task velocity list []       \n"
  "float64[6]  target_posx             # target task position list []\n"
  "  \n"
  "float64[6]  dynamic_tor             # dynamic torque\n"
  "float64[6]  actual_jts              # joint torque sensor\n"
  "float64[6]  actual_ejt              # external joint torque\n"
  "float64[6]  actual_ett              # external tool torque\n"
  "\n"
  "int8[6]     actual_bk               # brake status \n"
  "float64[6]  actual_mc               # motor current \n"
  "float64[6]  actual_mt               # motor temperature\n"
  "\n"
  "int8        solution_space          # Solution Space (0 ~ 7)\n"
  "float64     sync_time               # internal clock counter   \n"
  "int8[5]     actual_bt               # cockpit(robot button) info.\n"
  "std_msgs/Float64MultiArray[] rotation_matrix  # Rotation Matrix [3][3]\n"
  "\n"
  "\n"
  "int8[16]    ctrlbox_digital_input   # Digital Input in Control Box(0 ~ 15 ; 0 : ON, 1 : OFF)\n"
  "int8[16]    ctrlbox_digital_output  # Digital Output in Control Box(0 ~ 15 ; 0 : ON, 1 : OFF)\n"
  "\n"
  "int8[6]     flange_digital_input    # Digital Input in Flange(0 ~ 5 ; 0 : ON, 1 : OFF) x1 port : 0 ~ 2, x2 port : 3 ~ 5\n"
  "int8[6]     flange_digital_output   # Digital Output in Flange(0 ~ 5 ; 0 : ON, 1 : OFF)\n"
  "\n"
  "ModbusState[] modbus_state          # Custom msg for modbus state(refer to ModbusState.msg)\n"
  "int32 \\t    access_control          # \n"
  "bool        homming_completed       #\n"
  "bool        tp_initialized          #\n"
  "int8        mastering_need          #\n"
  "bool        drl_stopped             #\n"
  "bool        disconnected            #\n"
  "\n"
  "#____________________________________________________________________________________________\n"
  "# The following messages have been updated since version M2.50 or higher.\n"
  "#____________________________________________________________________________________________\n"
  "float64[6]  f_actual_w2b                             # world to base releation\n"
  "std_msgs/Float64MultiArray[] f_current_pos_world     # Wolrd position actual value [2][6] : (0: tool, 1: flange) [mm, degree] \n"
  "float64[6]  f_current_vel_world                      # World velocity Actual Value [mm/sec, degree/sec]\n"
  "float64[6]  f_world_ext_target_torque                # External Task Force/Torque [N, Nm]\n"
  "float64[6]  f_target_pos_world                       # World target Position [mm, degree]\n"
  "float64[6]  f_target_vel_world                       # World target Velocity [mm/sec, degree/sec]\n"
  "std_msgs/Float64MultiArray[] f_rotation_matrix_world # World rotation matrix [3][3]\n"
  "int8        i_actual_user_coord_num                  # Actual user coord number ## 101 ~ 120\n"
  "int8        i_coord_ref                              # Coordinate Reference(base : 0  world : 2)\n"
  "std_msgs/Float64MultiArray[] f_current_pos_user      # User position Actual Value [2][6] : (0:tool, 1:flange) [mm, degree]\n"
  "float64[6]  f_current_vel_user                       # User velocity Actual Value [mm/sec, degree/sec]\n"
  "float64[6]  f_user_ext_task_torque                   # External Task Force/Torque [N, Nm]\n"
  "float64[6]  f_target_pos_user                        # User target Position [mm, degree]\n"
  "float64[6]  f_target_vel_user                        # User target Velocity [mm/sec, degree/sec]\n"
  "std_msgs/Float64MultiArray[] f_rotation_matrix_user  # User rotation matrix [3][3] \n"
  "float64[6]  f_actual_analog_input                    # Analog input data ## Current mode : 0~20.0[mA] , Voltage mode : 0~10.0[V]\n"
  "bool[3]     b_actual_switch_input                    # Switch input data[3] \n"
  "bool[2]     b_actual_safety_input                    # Safety input data[2]\n"
  "int8[2]     i_actual_analog_input_type               # Analog input type[2]  index = channel, type: current(0), voltage(1)  \n"
  "float64[2]  f_target_analog_output                   # Analog output data ## Current mode : 0~20.0[mA] , Voltage mode : 0~10.0[V]\n"
  "int8[2]     i_target_analog_output_type              # Analog output type[2] index = channel, type: current(0), voltage(1)\n"
  "bool[2]     b_actual_encorder_strove_signal          # Encorder strove signal\n"
  "int8[2]     i_actual_encorder_raw_data               # Encorder raw data   \n"
  "bool[2]     b_actual_encorder_reset_signal           # Encorder reset signal";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__RobotState__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__RobotState__TYPE_NAME, 24, 24},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 5771, 5771},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__RobotState__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[5];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 5, 5};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__RobotState__get_individual_type_description_source(NULL),
    sources[1] = *dsr_msgs2__msg__ModbusState__get_individual_type_description_source(NULL);
    sources[2] = *std_msgs__msg__Float64MultiArray__get_individual_type_description_source(NULL);
    sources[3] = *std_msgs__msg__MultiArrayDimension__get_individual_type_description_source(NULL);
    sources[4] = *std_msgs__msg__MultiArrayLayout__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
