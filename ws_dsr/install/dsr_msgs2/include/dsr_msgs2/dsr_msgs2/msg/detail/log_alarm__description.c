// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/LogAlarm.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/log_alarm__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__LogAlarm__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x64, 0x9c, 0x5a, 0x50, 0xf6, 0x45, 0x81, 0x09,
      0xdb, 0x38, 0xd0, 0xe3, 0xc3, 0x58, 0x55, 0xb0,
      0xec, 0x0c, 0xd4, 0x1a, 0x00, 0xe7, 0xb4, 0xbf,
      0xcb, 0x31, 0x91, 0xc7, 0xec, 0x1a, 0xb6, 0x4d,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dsr_msgs2__msg__LogAlarm__TYPE_NAME[] = "dsr_msgs2/msg/LogAlarm";

// Define type names, field names, and default values
static char dsr_msgs2__msg__LogAlarm__FIELD_NAME__level[] = "level";
static char dsr_msgs2__msg__LogAlarm__FIELD_NAME__group[] = "group";
static char dsr_msgs2__msg__LogAlarm__FIELD_NAME__index[] = "index";
static char dsr_msgs2__msg__LogAlarm__FIELD_NAME__param[] = "param";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__LogAlarm__FIELDS[] = {
  {
    {dsr_msgs2__msg__LogAlarm__FIELD_NAME__level, 5, 5},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__LogAlarm__FIELD_NAME__group, 5, 5},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__LogAlarm__FIELD_NAME__index, 5, 5},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__LogAlarm__FIELD_NAME__param, 5, 5},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_STRING_ARRAY,
      3,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__msg__LogAlarm__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__LogAlarm__TYPE_NAME, 22, 22},
      {dsr_msgs2__msg__LogAlarm__FIELDS, 4, 4},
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
  "# log of alarm\n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "int32         level\n"
  "int32         group\n"
  "int32         index\n"
  "string[3]     param";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__LogAlarm__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__LogAlarm__TYPE_NAME, 22, 22},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 283, 283},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__LogAlarm__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__LogAlarm__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
