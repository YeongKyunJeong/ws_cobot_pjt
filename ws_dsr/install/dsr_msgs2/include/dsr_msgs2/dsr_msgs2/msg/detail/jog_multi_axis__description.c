// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/JogMultiAxis.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/jog_multi_axis__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__JogMultiAxis__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x31, 0xaf, 0xd1, 0x44, 0xd0, 0xb0, 0x1b, 0xae,
      0x68, 0x90, 0x0f, 0xd3, 0xcd, 0xf8, 0xd9, 0x5f,
      0x61, 0x14, 0x68, 0xf6, 0x38, 0x38, 0x75, 0x85,
      0xc0, 0xa1, 0x29, 0xb5, 0x58, 0x6a, 0x74, 0x81,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dsr_msgs2__msg__JogMultiAxis__TYPE_NAME[] = "dsr_msgs2/msg/JogMultiAxis";

// Define type names, field names, and default values
static char dsr_msgs2__msg__JogMultiAxis__FIELD_NAME__jog_axis[] = "jog_axis";
static char dsr_msgs2__msg__JogMultiAxis__FIELD_NAME__move_reference[] = "move_reference";
static char dsr_msgs2__msg__JogMultiAxis__FIELD_NAME__speed[] = "speed";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__JogMultiAxis__FIELDS[] = {
  {
    {dsr_msgs2__msg__JogMultiAxis__FIELD_NAME__jog_axis, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__JogMultiAxis__FIELD_NAME__move_reference, 14, 14},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__JogMultiAxis__FIELD_NAME__speed, 5, 5},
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
dsr_msgs2__msg__JogMultiAxis__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__JogMultiAxis__TYPE_NAME, 26, 26},
      {dsr_msgs2__msg__JogMultiAxis__FIELDS, 3, 3},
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
  "# multi jog\n"
  "# multi jog speed = (250mm/s x 1.73) x unit vecter x speed [%] \n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "float64[6]  jog_axis          # unit vecter of Task space [Tx, Ty, Tz, Rx, Ry, Rz] : -1.0 ~ +1.0 \n"
  "int8        move_reference    # 0 : MOVE_REFERENCE_BASE, 1 : MOVE_REFERENCE_TOOL, 2 : MOVE_REFERENCE_WORLD\n"
  "float64     speed             # jog speed [%]";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__JogMultiAxis__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__JogMultiAxis__TYPE_NAME, 26, 26},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 515, 515},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__JogMultiAxis__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__JogMultiAxis__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
