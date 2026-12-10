// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from onrobot_rg_msgs:msg/OnRobotRGOutput.idl
// generated code does not contain a copyright notice

#include "onrobot_rg_msgs/msg/detail/on_robot_rg_output__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_onrobot_rg_msgs
const rosidl_type_hash_t *
onrobot_rg_msgs__msg__OnRobotRGOutput__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xe5, 0x3e, 0x89, 0x4a, 0xc8, 0x7e, 0xbe, 0xe9,
      0x5a, 0xed, 0x46, 0x28, 0x23, 0xd1, 0xaa, 0xbf,
      0x79, 0xee, 0x92, 0xe2, 0xf0, 0xb9, 0xde, 0xe2,
      0x93, 0xec, 0xf0, 0x58, 0x24, 0x91, 0xfd, 0x11,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char onrobot_rg_msgs__msg__OnRobotRGOutput__TYPE_NAME[] = "onrobot_rg_msgs/msg/OnRobotRGOutput";

// Define type names, field names, and default values
static char onrobot_rg_msgs__msg__OnRobotRGOutput__FIELD_NAME__rgfr[] = "rgfr";
static char onrobot_rg_msgs__msg__OnRobotRGOutput__FIELD_NAME__rgwd[] = "rgwd";
static char onrobot_rg_msgs__msg__OnRobotRGOutput__FIELD_NAME__rctr[] = "rctr";

static rosidl_runtime_c__type_description__Field onrobot_rg_msgs__msg__OnRobotRGOutput__FIELDS[] = {
  {
    {onrobot_rg_msgs__msg__OnRobotRGOutput__FIELD_NAME__rgfr, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT16,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {onrobot_rg_msgs__msg__OnRobotRGOutput__FIELD_NAME__rgwd, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT16,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {onrobot_rg_msgs__msg__OnRobotRGOutput__FIELD_NAME__rctr, 4, 4},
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
onrobot_rg_msgs__msg__OnRobotRGOutput__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {onrobot_rg_msgs__msg__OnRobotRGOutput__TYPE_NAME, 35, 35},
      {onrobot_rg_msgs__msg__OnRobotRGOutput__FIELDS, 3, 3},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "# rgfr : The target force to be reached when gripping and holding a workpiece.\n"
  "#        It must be provided in 1/10th Newtons.\n"
  "#        The valid range is 0 to 400 for the RG2 and 0 to 1200 for the RG6.\n"
  "\n"
  "uint16 rgfr\n"
  "\n"
  "# rgwd : The target width between the finger to be moved to and maintained.\n"
  "#        It must be provided in 1/10th millimeters.\n"
  "#        The valid range is 0 to 1100 for the RG2 and 0 to 1600 for the RG6.\n"
  "#        Please note that the target width should be provided corrected for any fingertip offset,\n"
  "#        as it is measured between the insides of the aluminum fingers.\n"
  "\n"
  "uint16 rgwd\n"
  "\n"
  "# rctr : The control field is used to start and stop gripper motion.\n"
  "#        Only one option should be set at a time.\n"
  "#        Please note that the gripper will not start a new motion\n"
  "#        before the one currently being executed is done (see busy flag in the Status field).\n"
  "# 0x0001 - grip\n"
  "#          Start the motion, with the preset target force and width.\n"
  "#          Width is calculated without the fingertip offset.\n"
  "#          Please note that the gripper will ignore this command\n"
  "#          if the busy flag is set in the status field.\n"
  "# 0x0008 - stop\n"
  "#          Stop the current motion.\n"
  "# 0x0010 - grip_w_offset\n"
  "#          Same as grip, but width is calculated with the set fingertip offset.\n"
  "\n"
  "uint8 rctr";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
onrobot_rg_msgs__msg__OnRobotRGOutput__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {onrobot_rg_msgs__msg__OnRobotRGOutput__TYPE_NAME, 35, 35},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 1320, 1320},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
onrobot_rg_msgs__msg__OnRobotRGOutput__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *onrobot_rg_msgs__msg__OnRobotRGOutput__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
