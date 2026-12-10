// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/SpeedlStream.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/speedl_stream__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__SpeedlStream__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x56, 0x82, 0x4c, 0x1f, 0x89, 0x25, 0x02, 0x92,
      0x66, 0x83, 0xea, 0xe4, 0xbf, 0x3d, 0xb4, 0xa8,
      0x44, 0x93, 0x60, 0x05, 0xc9, 0x0f, 0x37, 0x72,
      0x70, 0xea, 0xb1, 0x80, 0xf6, 0x81, 0x56, 0xa1,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dsr_msgs2__msg__SpeedlStream__TYPE_NAME[] = "dsr_msgs2/msg/SpeedlStream";

// Define type names, field names, and default values
static char dsr_msgs2__msg__SpeedlStream__FIELD_NAME__vel[] = "vel";
static char dsr_msgs2__msg__SpeedlStream__FIELD_NAME__acc[] = "acc";
static char dsr_msgs2__msg__SpeedlStream__FIELD_NAME__time[] = "time";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__SpeedlStream__FIELDS[] = {
  {
    {dsr_msgs2__msg__SpeedlStream__FIELD_NAME__vel, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__SpeedlStream__FIELD_NAME__acc, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__SpeedlStream__FIELD_NAME__time, 4, 4},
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
dsr_msgs2__msg__SpeedlStream__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__SpeedlStream__TYPE_NAME, 26, 26},
      {dsr_msgs2__msg__SpeedlStream__FIELDS, 3, 3},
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
  "# speedl\n"
  "# \n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "float64[6] vel               # velocity\n"
  "float64[2] acc               # acceleration\n"
  "float64    time              # time";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__SpeedlStream__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__SpeedlStream__TYPE_NAME, 26, 26},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 320, 320},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__SpeedlStream__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__SpeedlStream__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
