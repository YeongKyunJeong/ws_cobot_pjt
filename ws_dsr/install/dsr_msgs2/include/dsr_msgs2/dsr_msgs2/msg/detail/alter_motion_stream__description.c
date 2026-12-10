// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/AlterMotionStream.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/alter_motion_stream__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__AlterMotionStream__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x9e, 0x9f, 0x78, 0xb1, 0xc3, 0xf1, 0x66, 0x17,
      0xae, 0x64, 0x90, 0xc9, 0xb0, 0x33, 0x28, 0x89,
      0x4a, 0x23, 0x56, 0xd8, 0xf0, 0xb7, 0x68, 0x03,
      0xbc, 0xf4, 0x42, 0x8c, 0x21, 0x3f, 0xf0, 0x4d,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dsr_msgs2__msg__AlterMotionStream__TYPE_NAME[] = "dsr_msgs2/msg/AlterMotionStream";

// Define type names, field names, and default values
static char dsr_msgs2__msg__AlterMotionStream__FIELD_NAME__pos[] = "pos";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__AlterMotionStream__FIELDS[] = {
  {
    {dsr_msgs2__msg__AlterMotionStream__FIELD_NAME__pos, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__msg__AlterMotionStream__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__AlterMotionStream__TYPE_NAME, 31, 31},
      {dsr_msgs2__msg__AlterMotionStream__FIELDS, 1, 1},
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
  "# alter_motion  \n"
  "# \n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "float64[6] pos               # position  ";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__AlterMotionStream__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__AlterMotionStream__TYPE_NAME, 31, 31},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 251, 251},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__AlterMotionStream__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__AlterMotionStream__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
