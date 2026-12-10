// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/ServolStream.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/servol_stream__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__ServolStream__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xfb, 0x02, 0xea, 0xb6, 0x1e, 0x85, 0x81, 0x56,
      0x39, 0x20, 0x3c, 0xe7, 0x85, 0xc9, 0x46, 0x56,
      0x7d, 0xfa, 0x0f, 0x73, 0x37, 0xc2, 0x2f, 0xb8,
      0x65, 0xcb, 0x0c, 0xba, 0x39, 0x6b, 0x0d, 0x2e,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dsr_msgs2__msg__ServolStream__TYPE_NAME[] = "dsr_msgs2/msg/ServolStream";

// Define type names, field names, and default values
static char dsr_msgs2__msg__ServolStream__FIELD_NAME__pos[] = "pos";
static char dsr_msgs2__msg__ServolStream__FIELD_NAME__vel[] = "vel";
static char dsr_msgs2__msg__ServolStream__FIELD_NAME__acc[] = "acc";
static char dsr_msgs2__msg__ServolStream__FIELD_NAME__time[] = "time";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__ServolStream__FIELDS[] = {
  {
    {dsr_msgs2__msg__ServolStream__FIELD_NAME__pos, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__ServolStream__FIELD_NAME__vel, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__ServolStream__FIELD_NAME__acc, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__ServolStream__FIELD_NAME__time, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__msg__ServolStream__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__ServolStream__TYPE_NAME, 26, 26},
      {dsr_msgs2__msg__ServolStream__FIELDS, 4, 4},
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
  "# servol\n"
  "# \n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "float64[6] pos               # position  \n"
  "float64[2] vel               # velocity\n"
  "float64[2] acc               # acceleration\n"
  "float64    time              # time";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__ServolStream__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__ServolStream__TYPE_NAME, 26, 26},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 362, 362},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__ServolStream__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__ServolStream__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
