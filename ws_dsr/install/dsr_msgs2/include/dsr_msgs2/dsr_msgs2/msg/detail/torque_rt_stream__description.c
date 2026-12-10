// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/TorqueRtStream.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/torque_rt_stream__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__TorqueRtStream__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x52, 0xb2, 0xaa, 0x93, 0x19, 0xdc, 0x86, 0x91,
      0xee, 0x9e, 0x3d, 0xfe, 0x26, 0x78, 0x58, 0x75,
      0xde, 0x21, 0xc1, 0x35, 0x66, 0xf6, 0x2b, 0xa5,
      0xc0, 0x30, 0x84, 0x11, 0xe9, 0x84, 0xc7, 0xc0,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dsr_msgs2__msg__TorqueRtStream__TYPE_NAME[] = "dsr_msgs2/msg/TorqueRtStream";

// Define type names, field names, and default values
static char dsr_msgs2__msg__TorqueRtStream__FIELD_NAME__tor[] = "tor";
static char dsr_msgs2__msg__TorqueRtStream__FIELD_NAME__time[] = "time";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__TorqueRtStream__FIELDS[] = {
  {
    {dsr_msgs2__msg__TorqueRtStream__FIELD_NAME__tor, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__TorqueRtStream__FIELD_NAME__time, 4, 4},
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
dsr_msgs2__msg__TorqueRtStream__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__TorqueRtStream__TYPE_NAME, 28, 28},
      {dsr_msgs2__msg__TorqueRtStream__FIELDS, 2, 2},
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
  "# torque_rt\n"
  "# \n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "float64[6] tor               # motor torque\n"
  "float64    time              # time";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__TorqueRtStream__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__TorqueRtStream__TYPE_NAME, 28, 28},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 283, 283},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__TorqueRtStream__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__TorqueRtStream__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
