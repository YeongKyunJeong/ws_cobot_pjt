// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/RobotStateRt.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/robot_state_rt__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__RobotStateRt__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x0f, 0x7d, 0xe3, 0xfa, 0xac, 0x20, 0x30, 0x6f,
      0x66, 0x69, 0x88, 0xd7, 0xdb, 0xf8, 0xe2, 0xfe,
      0x8b, 0x0d, 0x91, 0x33, 0x95, 0x5a, 0x38, 0x93,
      0x71, 0xf1, 0x08, 0x17, 0x2b, 0xc2, 0xb3, 0x74,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types
#include "std_msgs/msg/detail/multi_array_dimension__functions.h"
#include "std_msgs/msg/detail/float64_multi_array__functions.h"
#include "std_msgs/msg/detail/multi_array_layout__functions.h"

// Hashes for external referenced types
#ifndef NDEBUG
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

static char dsr_msgs2__msg__RobotStateRt__TYPE_NAME[] = "dsr_msgs2/msg/RobotStateRt";
static char std_msgs__msg__Float64MultiArray__TYPE_NAME[] = "std_msgs/msg/Float64MultiArray";
static char std_msgs__msg__MultiArrayDimension__TYPE_NAME[] = "std_msgs/msg/MultiArrayDimension";
static char std_msgs__msg__MultiArrayLayout__TYPE_NAME[] = "std_msgs/msg/MultiArrayLayout";

// Define type names, field names, and default values
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__time_stamp[] = "time_stamp";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_joint_position[] = "actual_joint_position";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_joint_position_abs[] = "actual_joint_position_abs";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_joint_velocity[] = "actual_joint_velocity";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_joint_velocity_abs[] = "actual_joint_velocity_abs";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_tcp_position[] = "actual_tcp_position";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_tcp_velocity[] = "actual_tcp_velocity";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_flange_position[] = "actual_flange_position";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_flange_velocity[] = "actual_flange_velocity";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_motor_torque[] = "actual_motor_torque";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_joint_torque[] = "actual_joint_torque";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__raw_joint_torque[] = "raw_joint_torque";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__raw_force_torque[] = "raw_force_torque";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__external_joint_torque[] = "external_joint_torque";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__external_tcp_force[] = "external_tcp_force";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__target_joint_position[] = "target_joint_position";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__target_joint_velocity[] = "target_joint_velocity";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__target_joint_acceleration[] = "target_joint_acceleration";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__target_motor_torque[] = "target_motor_torque";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__target_tcp_position[] = "target_tcp_position";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__target_tcp_velocity[] = "target_tcp_velocity";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__jacobian_matrix[] = "jacobian_matrix";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__gravity_torque[] = "gravity_torque";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__coriolis_matrix[] = "coriolis_matrix";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__mass_matrix[] = "mass_matrix";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__solution_space[] = "solution_space";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__singularity[] = "singularity";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__operation_speed_rate[] = "operation_speed_rate";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__joint_temperature[] = "joint_temperature";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__controller_digital_input[] = "controller_digital_input";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__controller_digital_output[] = "controller_digital_output";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__controller_analog_input_type[] = "controller_analog_input_type";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__controller_analog_input[] = "controller_analog_input";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__controller_analog_output_type[] = "controller_analog_output_type";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__controller_analog_output[] = "controller_analog_output";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__flange_digital_input[] = "flange_digital_input";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__flange_digital_output[] = "flange_digital_output";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__flange_analog_input[] = "flange_analog_input";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__external_encoder_strobe_count[] = "external_encoder_strobe_count";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__external_encoder_count[] = "external_encoder_count";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__goal_joint_position[] = "goal_joint_position";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__goal_tcp_position[] = "goal_tcp_position";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__robot_mode[] = "robot_mode";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__robot_state[] = "robot_state";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__control_mode[] = "control_mode";
static char dsr_msgs2__msg__RobotStateRt__FIELD_NAME__reserved[] = "reserved";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__RobotStateRt__FIELDS[] = {
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__time_stamp, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_joint_position, 21, 21},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_joint_position_abs, 25, 25},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_joint_velocity, 21, 21},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_joint_velocity_abs, 25, 25},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_tcp_position, 19, 19},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_tcp_velocity, 19, 19},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_flange_position, 22, 22},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_flange_velocity, 22, 22},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_motor_torque, 19, 19},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__actual_joint_torque, 19, 19},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__raw_joint_torque, 16, 16},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__raw_force_torque, 16, 16},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__external_joint_torque, 21, 21},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__external_tcp_force, 18, 18},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__target_joint_position, 21, 21},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__target_joint_velocity, 21, 21},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__target_joint_acceleration, 25, 25},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__target_motor_torque, 19, 19},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__target_tcp_position, 19, 19},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__target_tcp_velocity, 19, 19},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__jacobian_matrix, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_UNBOUNDED_SEQUENCE,
      0,
      0,
      {std_msgs__msg__Float64MultiArray__TYPE_NAME, 30, 30},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__gravity_torque, 14, 14},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__coriolis_matrix, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_UNBOUNDED_SEQUENCE,
      0,
      0,
      {std_msgs__msg__Float64MultiArray__TYPE_NAME, 30, 30},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__mass_matrix, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_UNBOUNDED_SEQUENCE,
      0,
      0,
      {std_msgs__msg__Float64MultiArray__TYPE_NAME, 30, 30},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__solution_space, 14, 14},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT16,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__singularity, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__operation_speed_rate, 20, 20},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__joint_temperature, 17, 17},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__controller_digital_input, 24, 24},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT16,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__controller_digital_output, 25, 25},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT16,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__controller_analog_input_type, 28, 28},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__controller_analog_input, 23, 23},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__controller_analog_output_type, 29, 29},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__controller_analog_output, 24, 24},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__flange_digital_input, 20, 20},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__flange_digital_output, 21, 21},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__flange_analog_input, 19, 19},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      4,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__external_encoder_strobe_count, 29, 29},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__external_encoder_count, 22, 22},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT16_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__goal_joint_position, 19, 19},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__goal_tcp_position, 17, 17},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__robot_mode, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__robot_state, 11, 11},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__control_mode, 12, 12},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT16,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotStateRt__FIELD_NAME__reserved, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8_ARRAY,
      256,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__msg__RobotStateRt__REFERENCED_TYPE_DESCRIPTIONS[] = {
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
dsr_msgs2__msg__RobotStateRt__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__RobotStateRt__TYPE_NAME, 26, 26},
      {dsr_msgs2__msg__RobotStateRt__FIELDS, 46, 46},
    },
    {dsr_msgs2__msg__RobotStateRt__REFERENCED_TYPE_DESCRIPTIONS, 3, 3},
  };
  if (!constructed) {
    assert(0 == memcmp(&std_msgs__msg__Float64MultiArray__EXPECTED_HASH, std_msgs__msg__Float64MultiArray__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = std_msgs__msg__Float64MultiArray__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&std_msgs__msg__MultiArrayDimension__EXPECTED_HASH, std_msgs__msg__MultiArrayDimension__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[1].fields = std_msgs__msg__MultiArrayDimension__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&std_msgs__msg__MultiArrayLayout__EXPECTED_HASH, std_msgs__msg__MultiArrayLayout__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[2].fields = std_msgs__msg__MultiArrayLayout__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "# timestamp at the data of data acquisition\n"
  "float64                      time_stamp\n"
  "# actual joint position from incremental encoder at motor side(used for control) [deg]\n"
  "float64[6]                   actual_joint_position\n"
  "# actual joint position from absolute encoder at link side (used for exact link position) [deg]\n"
  "float64[6]                   actual_joint_position_abs\n"
  "# actual joint velocity from incremental encoder at motor side [deg/s]\n"
  "float64[6]                   actual_joint_velocity\n"
  "# actual joint velocity from absolute encoder at link side [deg/s]\n"
  "float64[6]                   actual_joint_velocity_abs\n"
  "# actual robot tcp position w.r.t. base coordinates: (x, y, z, a, b, c), where (a, b, c) follows Euler ZYZ notation [mm, deg]\n"
  "float64[6]                   actual_tcp_position\n"
  "# actual robot tcp velocity w.r.t. base coordinates [mm, deg/s]\n"
  "float64[6]                   actual_tcp_velocity\n"
  "# actual robot flange position w.r.t. base coordinates: (x, y, z, a, b, c), where (a, b, c) follows Euler ZYZ notation [mm, deg]\n"
  "float64[6]                   actual_flange_position\n"
  "# robot flange velocity w.r.t. base coordinates [mm, deg/s]\n"
  "float64[6]                   actual_flange_velocity\n"
  "# actual motor torque applying gear ratio = gear_ratio * current2torque_constant * motor current [Nm]\n"
  "float64[6]                   actual_motor_torque\n"
  "# estimated joint torque by robot controller [Nm]\n"
  "float64[6]                   actual_joint_torque\n"
  "# calibrated joint torque sensor data [Nm]\n"
  "float64[6]                   raw_joint_torque\n"
  "# calibrated force torque sensor data w.r.t. flange coordinates [N, Nm]\n"
  "float64[6]                   raw_force_torque\n"
  "# estimated external joint torque [Nm]\n"
  "float64[6]                   external_joint_torque\n"
  "# estimated tcp force w.r.t. base coordinates [N, Nm] \n"
  "float64[6]                   external_tcp_force\n"
  "# target joint position [deg]\n"
  "float64[6]                   target_joint_position\n"
  "# target joint velocity [deg/s]\n"
  "float64[6]                   target_joint_velocity\n"
  "# target joint acceleration [deg/s^2] \n"
  "float64[6]                   target_joint_acceleration\n"
  "# target motor torque [Nm] \n"
  "float64[6]                   target_motor_torque\n"
  "# target tcp position w.r.t. base coordinates: (x, y, z, a, b, c), where (a, b, c) follows Euler ZYZ notation [mm, deg] \n"
  "float64[6]                   target_tcp_position\n"
  "# target tcp velocity w.r.t. base coordinates [mm, deg/s]\n"
  "float64[6]                   target_tcp_velocity\n"
  "# jacobian matrix=J(q) w.r.t. base coordinates\n"
  "std_msgs/Float64MultiArray[] jacobian_matrix\n"
  "# gravity torque=g(q) [Nm]\n"
  "float64[6]                   gravity_torque\n"
  "# coriolis matrix=C(q,q_dot)  [6][6]\n"
  "std_msgs/Float64MultiArray[] coriolis_matrix\n"
  "# mass matrix=M(q) [6][6]\n"
  "std_msgs/Float64MultiArray[] mass_matrix\n"
  "# robot configuration \n"
  "uint16                       solution_space\n"
  "# minimum singular value \n"
  "float64                      singularity\n"
  "# current operation speed rate(1~100 %) \n"
  "float64                      operation_speed_rate\n"
  "# joint temperature(celsius) \n"
  "float64[6]                   joint_temperature\n"
  "# controller digital input(16 channel) \n"
  "uint16                       controller_digital_input\n"
  "# controller digital output(16 channel) \n"
  "uint16                       controller_digital_output\n"
  "# controller analog input type(2 channel) \n"
  "uint8[2]                      controller_analog_input_type\n"
  "# controller analog input(2 channel) \n"
  "float64[2]                   controller_analog_input\n"
  "# controller analog output type(2 channel) \n"
  "uint8[2]                     controller_analog_output_type\n"
  "# controller analog output(2 channel) \n"
  "float64[2]                   controller_analog_output\n"
  "# flange digital input(A-Series: 2 channel, M/H-Series: 6 channel) \n"
  "uint8                        flange_digital_input\n"
  "# flange digital output(A-Series: 2 channel, M/H-Series: 6 channel) \n"
  "uint8                        flange_digital_output\n"
  "# flange analog input(A-Series: 2 channel, M/H-Series: 4 channel) \n"
  "float64[4]                   flange_analog_input\n"
  "# strobe count(increased by 1 when detecting setting edge) \n"
  "uint8[2]                     external_encoder_strobe_count\n"
  "# external encoder count \n"
  "uint16[2]                    external_encoder_count\n"
  "# final goal joint position (reserved) \n"
  "float64[6]                   goal_joint_position\n"
  "# final goal tcp position (reserved) \n"
  "float64[6]                   goal_tcp_position\n"
  "# ROBOT_MODE_MANUAL(0), ROBOT_MODE_AUTONOMOUS(1), ROBOT_MODE_MEASURE(2) \n"
  "uint8                        robot_mode\n"
  "# STATE_INITIALIZING(0), STATE_STANDBY(1), STATE_MOVING(2), STATE_SAFE_OFF(3), STATE_TEACHING(4), STATE_SAFE_STOP(5), STATE_EMERGENCY_STOP, STATE_HOMMING, STATE_RECOVERY, STATE_SAFE_STOP2, STATE_SAFE_OFF2, \n"
  "uint8                        robot_state\n"
  "# position control mode, torque mode \n"
  "uint16                       control_mode\n"
  "# Reserved \n"
  "uint8[256]                   reserved";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__RobotStateRt__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__RobotStateRt__TYPE_NAME, 26, 26},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 4868, 4868},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__RobotStateRt__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[4];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 4, 4};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__RobotStateRt__get_individual_type_description_source(NULL),
    sources[1] = *std_msgs__msg__Float64MultiArray__get_individual_type_description_source(NULL);
    sources[2] = *std_msgs__msg__MultiArrayDimension__get_individual_type_description_source(NULL);
    sources[3] = *std_msgs__msg__MultiArrayLayout__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
