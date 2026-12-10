// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/SpeedjRtStream.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/speedj_rt_stream__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__SpeedjRtStream__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x7f, 0xc1, 0x2d, 0xde, 0xea, 0x2e, 0x9e, 0x0c,
      0x88, 0xb5, 0x29, 0x38, 0xdf, 0xee, 0xe0, 0xa2,
      0x6d, 0x0f, 0x96, 0xba, 0x62, 0x63, 0x0e, 0xbb,
      0x6e, 0xa2, 0x02, 0xe2, 0x2b, 0x16, 0xf4, 0x89,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dsr_msgs2__msg__SpeedjRtStream__TYPE_NAME[] = "dsr_msgs2/msg/SpeedjRtStream";

// Define type names, field names, and default values
static char dsr_msgs2__msg__SpeedjRtStream__FIELD_NAME__vel[] = "vel";
static char dsr_msgs2__msg__SpeedjRtStream__FIELD_NAME__acc[] = "acc";
static char dsr_msgs2__msg__SpeedjRtStream__FIELD_NAME__time[] = "time";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__SpeedjRtStream__FIELDS[] = {
  {
    {dsr_msgs2__msg__SpeedjRtStream__FIELD_NAME__vel, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__SpeedjRtStream__FIELD_NAME__acc, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__SpeedjRtStream__FIELD_NAME__time, 4, 4},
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
dsr_msgs2__msg__SpeedjRtStream__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__SpeedjRtStream__TYPE_NAME, 28, 28},
      {dsr_msgs2__msg__SpeedjRtStream__FIELDS, 3, 3},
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
  "# speedj_rt\n"
  "# \n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "float64[6] vel               # velocity\n"
  "float64[6] acc               # acceleration\n"
  "float64    time              # time";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__SpeedjRtStream__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__SpeedjRtStream__TYPE_NAME, 28, 28},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 323, 323},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__SpeedjRtStream__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__SpeedjRtStream__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
