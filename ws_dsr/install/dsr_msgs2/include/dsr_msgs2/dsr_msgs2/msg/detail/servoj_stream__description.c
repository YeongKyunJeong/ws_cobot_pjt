// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/ServojStream.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/servoj_stream__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__ServojStream__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x8c, 0x32, 0xc3, 0x8e, 0x21, 0x74, 0x33, 0x6f,
      0x3d, 0xad, 0x19, 0xd0, 0xb4, 0x0e, 0xfc, 0x23,
      0x2f, 0xea, 0x3d, 0x05, 0xde, 0x25, 0x7f, 0x99,
      0x28, 0x94, 0xe2, 0x13, 0x26, 0x6c, 0x54, 0xc8,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dsr_msgs2__msg__ServojStream__TYPE_NAME[] = "dsr_msgs2/msg/ServojStream";

// Define type names, field names, and default values
static char dsr_msgs2__msg__ServojStream__FIELD_NAME__pos[] = "pos";
static char dsr_msgs2__msg__ServojStream__FIELD_NAME__vel[] = "vel";
static char dsr_msgs2__msg__ServojStream__FIELD_NAME__acc[] = "acc";
static char dsr_msgs2__msg__ServojStream__FIELD_NAME__time[] = "time";
static char dsr_msgs2__msg__ServojStream__FIELD_NAME__mode[] = "mode";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__ServojStream__FIELDS[] = {
  {
    {dsr_msgs2__msg__ServojStream__FIELD_NAME__pos, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__ServojStream__FIELD_NAME__vel, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__ServojStream__FIELD_NAME__acc, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__ServojStream__FIELD_NAME__time, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__ServojStream__FIELD_NAME__mode, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__msg__ServojStream__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__ServojStream__TYPE_NAME, 26, 26},
      {dsr_msgs2__msg__ServojStream__FIELDS, 5, 5},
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
  "# servoj\n"
  "# \n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "float64[6] pos               # position  \n"
  "float64[6] vel               # velocity\n"
  "float64[6] acc               # acceleration\n"
  "float64    time              # time\n"
  "int8       mode              # servoj mode; 0:DR_SERVO_OVERRIDE, 1:DR_SERVO_QUEUE";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__ServojStream__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__ServojStream__TYPE_NAME, 26, 26},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 444, 444},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__ServojStream__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__ServojStream__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
