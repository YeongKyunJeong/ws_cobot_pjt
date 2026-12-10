// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:srv/GetModbusInput.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/srv/detail/get_modbus_input__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__GetModbusInput__get_type_hash(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xfe, 0xa4, 0xd1, 0x00, 0x01, 0x70, 0xad, 0x30,
      0xa8, 0x9e, 0x0e, 0x6c, 0xfd, 0x91, 0xf6, 0x6b,
      0xff, 0x34, 0x0a, 0xac, 0xc3, 0x6f, 0xc5, 0x87,
      0x6e, 0x98, 0xe9, 0xbe, 0x91, 0x69, 0xf6, 0xcb,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__GetModbusInput_Request__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x57, 0x27, 0x32, 0xf1, 0xfb, 0x4b, 0x49, 0x8e,
      0x7c, 0x9e, 0xd4, 0x8f, 0x99, 0x78, 0x02, 0xd6,
      0x59, 0x84, 0xd8, 0x05, 0xef, 0x2c, 0x59, 0x59,
      0x61, 0xdc, 0x0f, 0xb5, 0x34, 0xbb, 0x97, 0x93,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__GetModbusInput_Response__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x15, 0x68, 0xa6, 0x0f, 0x14, 0x25, 0x84, 0x9d,
      0x30, 0x6b, 0x60, 0xdb, 0xb0, 0xe5, 0x58, 0xdc,
      0xcb, 0x43, 0xa4, 0x36, 0x6e, 0x13, 0x35, 0x60,
      0x78, 0x10, 0xd4, 0x21, 0xa9, 0x24, 0x39, 0xbb,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__GetModbusInput_Event__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xce, 0x7b, 0x80, 0x24, 0x26, 0xe1, 0xe3, 0x27,
      0x39, 0x12, 0xe9, 0x9d, 0xe3, 0xda, 0x58, 0x36,
      0x72, 0x53, 0x16, 0xd1, 0x9a, 0x4c, 0x52, 0x8e,
      0x2f, 0xf7, 0x49, 0x8e, 0x90, 0x5a, 0xb8, 0x3a,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types
#include "builtin_interfaces/msg/detail/time__functions.h"
#include "service_msgs/msg/detail/service_event_info__functions.h"

// Hashes for external referenced types
#ifndef NDEBUG
static const rosidl_type_hash_t builtin_interfaces__msg__Time__EXPECTED_HASH = {1, {
    0xb1, 0x06, 0x23, 0x5e, 0x25, 0xa4, 0xc5, 0xed,
    0x35, 0x09, 0x8a, 0xa0, 0xa6, 0x1a, 0x3e, 0xe9,
    0xc9, 0xb1, 0x8d, 0x19, 0x7f, 0x39, 0x8b, 0x0e,
    0x42, 0x06, 0xce, 0xa9, 0xac, 0xf9, 0xc1, 0x97,
  }};
static const rosidl_type_hash_t service_msgs__msg__ServiceEventInfo__EXPECTED_HASH = {1, {
    0x41, 0xbc, 0xbb, 0xe0, 0x7a, 0x75, 0xc9, 0xb5,
    0x2b, 0xc9, 0x6b, 0xfd, 0x5c, 0x24, 0xd7, 0xf0,
    0xfc, 0x0a, 0x08, 0xc0, 0xcb, 0x79, 0x21, 0xb3,
    0x37, 0x3c, 0x57, 0x32, 0x34, 0x5a, 0x6f, 0x45,
  }};
#endif

static char dsr_msgs2__srv__GetModbusInput__TYPE_NAME[] = "dsr_msgs2/srv/GetModbusInput";
static char builtin_interfaces__msg__Time__TYPE_NAME[] = "builtin_interfaces/msg/Time";
static char dsr_msgs2__srv__GetModbusInput_Event__TYPE_NAME[] = "dsr_msgs2/srv/GetModbusInput_Event";
static char dsr_msgs2__srv__GetModbusInput_Request__TYPE_NAME[] = "dsr_msgs2/srv/GetModbusInput_Request";
static char dsr_msgs2__srv__GetModbusInput_Response__TYPE_NAME[] = "dsr_msgs2/srv/GetModbusInput_Response";
static char service_msgs__msg__ServiceEventInfo__TYPE_NAME[] = "service_msgs/msg/ServiceEventInfo";

// Define type names, field names, and default values
static char dsr_msgs2__srv__GetModbusInput__FIELD_NAME__request_message[] = "request_message";
static char dsr_msgs2__srv__GetModbusInput__FIELD_NAME__response_message[] = "response_message";
static char dsr_msgs2__srv__GetModbusInput__FIELD_NAME__event_message[] = "event_message";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__GetModbusInput__FIELDS[] = {
  {
    {dsr_msgs2__srv__GetModbusInput__FIELD_NAME__request_message, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__GetModbusInput_Request__TYPE_NAME, 36, 36},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetModbusInput__FIELD_NAME__response_message, 16, 16},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__GetModbusInput_Response__TYPE_NAME, 37, 37},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetModbusInput__FIELD_NAME__event_message, 13, 13},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__GetModbusInput_Event__TYPE_NAME, 34, 34},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__GetModbusInput__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetModbusInput_Event__TYPE_NAME, 34, 34},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetModbusInput_Request__TYPE_NAME, 36, 36},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetModbusInput_Response__TYPE_NAME, 37, 37},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__GetModbusInput__get_type_description(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__GetModbusInput__TYPE_NAME, 28, 28},
      {dsr_msgs2__srv__GetModbusInput__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__GetModbusInput__REFERENCED_TYPE_DESCRIPTIONS, 5, 5},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__GetModbusInput_Event__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__GetModbusInput_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[3].fields = dsr_msgs2__srv__GetModbusInput_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[4].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__GetModbusInput_Request__FIELD_NAME__name[] = "name";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__GetModbusInput_Request__FIELDS[] = {
  {
    {dsr_msgs2__srv__GetModbusInput_Request__FIELD_NAME__name, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_STRING,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__GetModbusInput_Request__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__GetModbusInput_Request__TYPE_NAME, 36, 36},
      {dsr_msgs2__srv__GetModbusInput_Request__FIELDS, 1, 1},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__GetModbusInput_Response__FIELD_NAME__value[] = "value";
static char dsr_msgs2__srv__GetModbusInput_Response__FIELD_NAME__success[] = "success";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__GetModbusInput_Response__FIELDS[] = {
  {
    {dsr_msgs2__srv__GetModbusInput_Response__FIELD_NAME__value, 5, 5},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetModbusInput_Response__FIELD_NAME__success, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__GetModbusInput_Response__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__GetModbusInput_Response__TYPE_NAME, 37, 37},
      {dsr_msgs2__srv__GetModbusInput_Response__FIELDS, 2, 2},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__GetModbusInput_Event__FIELD_NAME__info[] = "info";
static char dsr_msgs2__srv__GetModbusInput_Event__FIELD_NAME__request[] = "request";
static char dsr_msgs2__srv__GetModbusInput_Event__FIELD_NAME__response[] = "response";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__GetModbusInput_Event__FIELDS[] = {
  {
    {dsr_msgs2__srv__GetModbusInput_Event__FIELD_NAME__info, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetModbusInput_Event__FIELD_NAME__request, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__GetModbusInput_Request__TYPE_NAME, 36, 36},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetModbusInput_Event__FIELD_NAME__response, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__GetModbusInput_Response__TYPE_NAME, 37, 37},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__GetModbusInput_Event__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetModbusInput_Request__TYPE_NAME, 36, 36},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetModbusInput_Response__TYPE_NAME, 37, 37},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__GetModbusInput_Event__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__GetModbusInput_Event__TYPE_NAME, 34, 34},
      {dsr_msgs2__srv__GetModbusInput_Event__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__GetModbusInput_Event__REFERENCED_TYPE_DESCRIPTIONS, 4, 4},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__GetModbusInput_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__GetModbusInput_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[3].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "#____________________________________________________________________________________________\n"
  "# get_modbus_input  \n"
  "# This service reads the signal from the Modbus system.\n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "string      name    # modbus signal symbol\n"
  "---\n"
  "int32       value    # modbus signal value\n"
  "bool        success";

static char srv_encoding[] = "srv";
static char implicit_encoding[] = "implicit";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__GetModbusInput__get_individual_type_description_source(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__GetModbusInput__TYPE_NAME, 28, 28},
    {srv_encoding, 3, 3},
    {toplevel_type_raw_source, 375, 375},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__GetModbusInput_Request__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__GetModbusInput_Request__TYPE_NAME, 36, 36},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__GetModbusInput_Response__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__GetModbusInput_Response__TYPE_NAME, 37, 37},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__GetModbusInput_Event__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__GetModbusInput_Event__TYPE_NAME, 34, 34},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__GetModbusInput__get_type_description_sources(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[6];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 6, 6};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__GetModbusInput__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__GetModbusInput_Event__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__GetModbusInput_Request__get_individual_type_description_source(NULL);
    sources[4] = *dsr_msgs2__srv__GetModbusInput_Response__get_individual_type_description_source(NULL);
    sources[5] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__GetModbusInput_Request__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__GetModbusInput_Request__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__GetModbusInput_Response__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__GetModbusInput_Response__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__GetModbusInput_Event__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[5];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 5, 5};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__GetModbusInput_Event__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__GetModbusInput_Request__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__GetModbusInput_Response__get_individual_type_description_source(NULL);
    sources[4] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
