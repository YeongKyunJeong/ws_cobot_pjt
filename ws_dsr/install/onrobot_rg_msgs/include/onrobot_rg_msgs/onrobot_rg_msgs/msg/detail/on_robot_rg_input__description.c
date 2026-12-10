// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from onrobot_rg_msgs:msg/OnRobotRGInput.idl
// generated code does not contain a copyright notice

#include "onrobot_rg_msgs/msg/detail/on_robot_rg_input__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_onrobot_rg_msgs
const rosidl_type_hash_t *
onrobot_rg_msgs__msg__OnRobotRGInput__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xa2, 0xba, 0x4b, 0xb3, 0x6b, 0xff, 0xcb, 0xa9,
      0x5d, 0xc6, 0xaa, 0xe4, 0x52, 0x94, 0xbe, 0x1e,
      0xe2, 0x71, 0x26, 0xc0, 0xea, 0x86, 0x6b, 0x7a,
      0x0b, 0xbd, 0x56, 0x67, 0xf5, 0x72, 0xb9, 0xef,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char onrobot_rg_msgs__msg__OnRobotRGInput__TYPE_NAME[] = "onrobot_rg_msgs/msg/OnRobotRGInput";

// Define type names, field names, and default values
static char onrobot_rg_msgs__msg__OnRobotRGInput__FIELD_NAME__gfof[] = "gfof";
static char onrobot_rg_msgs__msg__OnRobotRGInput__FIELD_NAME__ggwd[] = "ggwd";
static char onrobot_rg_msgs__msg__OnRobotRGInput__FIELD_NAME__gsta[] = "gsta";
static char onrobot_rg_msgs__msg__OnRobotRGInput__FIELD_NAME__gwdf[] = "gwdf";

static rosidl_runtime_c__type_description__Field onrobot_rg_msgs__msg__OnRobotRGInput__FIELDS[] = {
  {
    {onrobot_rg_msgs__msg__OnRobotRGInput__FIELD_NAME__gfof, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT16,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {onrobot_rg_msgs__msg__OnRobotRGInput__FIELD_NAME__ggwd, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT16,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {onrobot_rg_msgs__msg__OnRobotRGInput__FIELD_NAME__gsta, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {onrobot_rg_msgs__msg__OnRobotRGInput__FIELD_NAME__gwdf, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT16,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
onrobot_rg_msgs__msg__OnRobotRGInput__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {onrobot_rg_msgs__msg__OnRobotRGInput__TYPE_NAME, 34, 34},
      {onrobot_rg_msgs__msg__OnRobotRGInput__FIELDS, 4, 4},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "# gfof : Current fingertip offset in 1/10 millimeters. The value is a signed two's complement number.\n"
  "\n"
  "uint16 gfof\n"
  "\n"
  "# ggwd : Current width between the gripper fingers in 1/10 millimeters.\n"
  "#        The width is provided without any fingertip offset, as it is measured between the insides of the aluminum fingers.\n"
  "\n"
  "uint16 ggwd\n"
  "\n"
  "# gsta : Current device status, which indicates the status of the gripper and its motion.\n"
  "# Bit       - Name              - Description\n"
  "# 0 (LSB)   - Busy              - High (1) when a motion is ongoing, low (0) when not. The gripper will only accept new commands when this flag is low.\n"
  "# 1         - Grip detected     - High (1) when an internal- or external grip is detected.\n"
  "# 2         - S1 pushed         - High (1) when safety switch 1 is pushed.\n"
  "# 3         - S1 trigged        - High (1) when safety circuit 1 is activated. The gripper will not move while this flag is high.\n"
  "# 4         - S2 pushed         - High (1) when safety switch 2 is pushed.\n"
  "# 5         - S2 trigged        - High (1) when safety circuit 2 is activated. The gripper will not move while this flag is high.\n"
  "# 6         - Safety error      - High (1) when on power on any of the safety switch is pushed.\n"
  "# 7 - 15    - Reserved          - Not used.\n"
  "\n"
  "uint8 gsta\n"
  "\n"
  "# gwdf : Current width between the gripper fingers in 1/10 millimeters.\n"
  "#        The set fingertip offset is considered.\n"
  "\n"
  "uint16 gwdf";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
onrobot_rg_msgs__msg__OnRobotRGInput__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {onrobot_rg_msgs__msg__OnRobotRGInput__TYPE_NAME, 34, 34},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 1402, 1402},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
onrobot_rg_msgs__msg__OnRobotRGInput__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *onrobot_rg_msgs__msg__OnRobotRGInput__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
