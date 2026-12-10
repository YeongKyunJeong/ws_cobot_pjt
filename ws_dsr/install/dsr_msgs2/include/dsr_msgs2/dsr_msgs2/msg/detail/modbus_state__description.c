// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:msg/ModbusState.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/msg/detail/modbus_state__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__msg__ModbusState__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xe2, 0x01, 0xc6, 0xda, 0x1f, 0x61, 0x7a, 0x18,
      0xc7, 0x9d, 0x39, 0x03, 0x16, 0xbe, 0x02, 0x53,
      0xa7, 0xe4, 0x1a, 0xfc, 0xa3, 0xd4, 0x53, 0xc0,
      0xca, 0x84, 0x34, 0xc1, 0x36, 0xbf, 0x4d, 0x3d,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dsr_msgs2__msg__ModbusState__TYPE_NAME[] = "dsr_msgs2/msg/ModbusState";

// Define type names, field names, and default values
static char dsr_msgs2__msg__ModbusState__FIELD_NAME__modbus_symbol[] = "modbus_symbol";
static char dsr_msgs2__msg__ModbusState__FIELD_NAME__modbus_value[] = "modbus_value";

static rosidl_runtime_c__type_description__Field dsr_msgs2__msg__ModbusState__FIELDS[] = {
  {
    {dsr_msgs2__msg__ModbusState__FIELD_NAME__modbus_symbol, 13, 13},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_STRING,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__ModbusState__FIELD_NAME__modbus_value, 12, 12},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__msg__ModbusState__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__msg__ModbusState__TYPE_NAME, 25, 25},
      {dsr_msgs2__msg__ModbusState__FIELDS, 2, 2},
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
  "#Custom msg for RobotState.msg -- MAX_SIZE = 100\n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "string  modbus_symbol    # Modbus Signal Name\n"
  "int32   modbus_value     # Modbus Register Value (Unsigned : 0 ~ 65535)";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__msg__ModbusState__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__msg__ModbusState__TYPE_NAME, 25, 25},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 355, 355},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__msg__ModbusState__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__msg__ModbusState__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
