// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/ServolRtStream.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/servol_rt_stream__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__ServolRtStream__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x72, 0x19, 0xda, 0xc8, 0x69, 0x5d, 0xf8, 0x49,
      0xae, 0xf8, 0x35, 0x7b, 0x21, 0x21, 0xed, 0xbb,
      0xcc, 0x78, 0x8e, 0x33, 0x31, 0x02, 0x44, 0xa8,
      0x62, 0x32, 0x4f, 0xfb, 0xcd, 0x06, 0x1e, 0xe6,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dsr_msgs2__msg__ServolRtStream__TYPE_NAME[] = "dsr_msgs2/msg/ServolRtStream";

// Define type names, field names, and default values
static char dsr_msgs2__msg__ServolRtStream__FIELD_NAME__pos[] = "pos";
static char dsr_msgs2__msg__ServolRtStream__FIELD_NAME__vel[] = "vel";
static char dsr_msgs2__msg__ServolRtStream__FIELD_NAME__acc[] = "acc";
static char dsr_msgs2__msg__ServolRtStream__FIELD_NAME__time[] = "time";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__ServolRtStream__FIELDS[] = {
  {
    {dsr_msgs2__msg__ServolRtStream__FIELD_NAME__pos, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__ServolRtStream__FIELD_NAME__vel, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__ServolRtStream__FIELD_NAME__acc, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__ServolRtStream__FIELD_NAME__time, 4, 4},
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
dsr_msgs2__msg__ServolRtStream__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__ServolRtStream__TYPE_NAME, 28, 28},
      {dsr_msgs2__msg__ServolRtStream__FIELDS, 4, 4},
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
  "# servol_rt\n"
  "# \n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "float64[6] pos               # position  \n"
  "float64[6] vel               # velocity\n"
  "float64[6] acc               # acceleration\n"
  "float64    time              # time";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__ServolRtStream__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__ServolRtStream__TYPE_NAME, 28, 28},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 365, 365},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__ServolRtStream__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__ServolRtStream__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
