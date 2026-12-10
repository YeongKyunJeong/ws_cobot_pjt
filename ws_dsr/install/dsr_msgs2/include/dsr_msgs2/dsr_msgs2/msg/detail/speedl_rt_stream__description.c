// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/SpeedlRtStream.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/speedl_rt_stream__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__SpeedlRtStream__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x45, 0x7e, 0xc2, 0x30, 0x57, 0x70, 0x8e, 0xc2,
      0xa4, 0x33, 0xe2, 0x5b, 0x07, 0xab, 0x00, 0x18,
      0x70, 0x2f, 0x12, 0x95, 0xd8, 0xf8, 0xe8, 0xae,
      0xa2, 0xbb, 0x23, 0xa2, 0xcc, 0xe9, 0x31, 0x8f,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dsr_msgs2__msg__SpeedlRtStream__TYPE_NAME[] = "dsr_msgs2/msg/SpeedlRtStream";

// Define type names, field names, and default values
static char dsr_msgs2__msg__SpeedlRtStream__FIELD_NAME__vel[] = "vel";
static char dsr_msgs2__msg__SpeedlRtStream__FIELD_NAME__acc[] = "acc";
static char dsr_msgs2__msg__SpeedlRtStream__FIELD_NAME__time[] = "time";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__SpeedlRtStream__FIELDS[] = {
  {
    {dsr_msgs2__msg__SpeedlRtStream__FIELD_NAME__vel, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__SpeedlRtStream__FIELD_NAME__acc, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__SpeedlRtStream__FIELD_NAME__time, 4, 4},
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
dsr_msgs2__msg__SpeedlRtStream__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__SpeedlRtStream__TYPE_NAME, 28, 28},
      {dsr_msgs2__msg__SpeedlRtStream__FIELDS, 3, 3},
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
  "# speedl_rt\n"
  "# \n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "float64[6] vel               # velocity\n"
  "float64[6] acc               # acceleration\n"
  "float64    time              # time";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__SpeedlRtStream__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__SpeedlRtStream__TYPE_NAME, 28, 28},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 323, 323},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__SpeedlRtStream__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__SpeedlRtStream__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
