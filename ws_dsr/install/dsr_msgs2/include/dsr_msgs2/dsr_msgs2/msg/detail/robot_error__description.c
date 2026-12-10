// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/RobotError.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/robot_error__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__RobotError__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xe0, 0xe2, 0x4f, 0x26, 0xda, 0x04, 0xf7, 0xf9,
      0x9b, 0xf9, 0x8c, 0xe3, 0xf0, 0xaa, 0xdb, 0x5e,
      0x7a, 0x47, 0x13, 0xd7, 0xc3, 0x78, 0x57, 0xca,
      0x0d, 0x02, 0x04, 0xe4, 0xb4, 0x24, 0x56, 0x2d,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dsr_msgs2__msg__RobotError__TYPE_NAME[] = "dsr_msgs2/msg/RobotError";

// Define type names, field names, and default values
static char dsr_msgs2__msg__RobotError__FIELD_NAME__level[] = "level";
static char dsr_msgs2__msg__RobotError__FIELD_NAME__group[] = "group";
static char dsr_msgs2__msg__RobotError__FIELD_NAME__code[] = "code";
static char dsr_msgs2__msg__RobotError__FIELD_NAME__msg1[] = "msg1";
static char dsr_msgs2__msg__RobotError__FIELD_NAME__msg2[] = "msg2";
static char dsr_msgs2__msg__RobotError__FIELD_NAME__msg3[] = "msg3";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__RobotError__FIELDS[] = {
  {
    {dsr_msgs2__msg__RobotError__FIELD_NAME__level, 5, 5},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotError__FIELD_NAME__group, 5, 5},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotError__FIELD_NAME__code, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotError__FIELD_NAME__msg1, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_STRING,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotError__FIELD_NAME__msg2, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_STRING,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__RobotError__FIELD_NAME__msg3, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_STRING,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__msg__RobotError__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__RobotError__TYPE_NAME, 24, 24},
      {dsr_msgs2__msg__RobotError__FIELDS, 6, 6},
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
  "# [ robot error msg ] \n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "int32    level   # INFO =1, WARN =2, ERROR =3 \n"
  "int32    group   # SYSTEM =1, MOTION =2, TP =3, INVERTER =4, SAFETY_CONTROLLER =5   \n"
  "int32    code    # error code \n"
  "string    msg1    # error msg 1\n"
  "string    msg2    # error msg 2\n"
  "string    msg3    # error msg 3";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__RobotError__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__RobotError__TYPE_NAME, 24, 24},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 471, 471},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__RobotError__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__RobotError__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
