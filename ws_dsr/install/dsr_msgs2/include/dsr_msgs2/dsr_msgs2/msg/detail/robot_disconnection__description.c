// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/RobotDisconnection.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/robot_disconnection__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__RobotDisconnection__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xa9, 0x51, 0x5a, 0x0d, 0x0c, 0xa3, 0xe5, 0xbe,
      0x1a, 0x84, 0x06, 0x3d, 0x92, 0x4c, 0xe3, 0x01,
      0xdc, 0xa2, 0x1e, 0x9a, 0x4f, 0xa8, 0xd7, 0x75,
      0xac, 0x12, 0xa2, 0xbd, 0x97, 0x25, 0x12, 0xaf,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dsr_msgs2__msg__RobotDisconnection__TYPE_NAME[] = "dsr_msgs2/msg/RobotDisconnection";

// Define type names, field names, and default values
static char dsr_msgs2__msg__RobotDisconnection__FIELD_NAME__structure_needs_at_least_one_member[] = "structure_needs_at_least_one_member";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__RobotDisconnection__FIELDS[] = {
  {
    {dsr_msgs2__msg__RobotDisconnection__FIELD_NAME__structure_needs_at_least_one_member, 35, 35},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__msg__RobotDisconnection__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__RobotDisconnection__TYPE_NAME, 32, 32},
      {dsr_msgs2__msg__RobotDisconnection__FIELDS, 1, 1},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "### Event driven when the robot connection losts.";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__RobotDisconnection__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__RobotDisconnection__TYPE_NAME, 32, 32},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 49, 49},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__RobotDisconnection__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__RobotDisconnection__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
