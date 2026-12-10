// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/RobotStop.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/robot_stop__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__RobotStop__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x07, 0xd8, 0x35, 0xee, 0xad, 0x6a, 0xd9, 0x2f,
      0xd6, 0x79, 0xa7, 0x8b, 0xa9, 0xbd, 0xbd, 0x47,
      0x34, 0xbc, 0x96, 0x75, 0x45, 0xdb, 0x0c, 0x14,
      0x44, 0xf9, 0xc1, 0x71, 0xc6, 0xa2, 0x83, 0x5a,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dsr_msgs2__msg__RobotStop__TYPE_NAME[] = "dsr_msgs2/msg/RobotStop";

// Define type names, field names, and default values
static char dsr_msgs2__msg__RobotStop__FIELD_NAME__stop_mode[] = "stop_mode";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__RobotStop__FIELDS[] = {
  {
    {dsr_msgs2__msg__RobotStop__FIELD_NAME__stop_mode, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__msg__RobotStop__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__RobotStop__TYPE_NAME, 23, 23},
      {dsr_msgs2__msg__RobotStop__FIELDS, 1, 1},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "#____________________________________________________________________________________________\n"
  "# [ robot stop mode ] \n"
  "# 0 : STOP_TYPE_QUICK_STO\n"
  "# 1 : STOP_TYPE_QUICK\n"
  "# 2 : STOP_TYPE_SLOW\n"
  "# 3 : STOP_TYPE_HOLD = STOP_TYPE_EMERGENCY\n"
  "#\n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "int32 stop_mode  ";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__RobotStop__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__RobotStop__TYPE_NAME, 23, 23},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 344, 344},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__RobotStop__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__RobotStop__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
