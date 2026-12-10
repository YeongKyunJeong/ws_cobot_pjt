// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:srv/GetToolForce.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/srv/detail/get_tool_force__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__GetToolForce__get_type_hash(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x70, 0x7d, 0x81, 0xa4, 0xfb, 0x47, 0x93, 0x32,
      0x31, 0xa1, 0x3f, 0x64, 0x86, 0x45, 0x36, 0xd7,
      0x49, 0x26, 0x87, 0xa7, 0xd9, 0x67, 0x11, 0x85,
      0x34, 0x87, 0x54, 0x5c, 0xc0, 0xab, 0x29, 0x17,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__GetToolForce_Request__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xd8, 0x3a, 0x5f, 0x53, 0x3a, 0xb5, 0xc6, 0x48,
      0x1e, 0xe5, 0x15, 0x38, 0x68, 0x6d, 0xec, 0xda,
      0x30, 0x09, 0xfd, 0x51, 0x79, 0x42, 0xb1, 0xf5,
      0xec, 0xa7, 0x3f, 0xf3, 0xe0, 0x61, 0xe4, 0xd5,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__GetToolForce_Response__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x75, 0xfe, 0x26, 0xf9, 0x8d, 0xdf, 0x76, 0x55,
      0xa8, 0xba, 0xa4, 0x21, 0x25, 0x3e, 0x04, 0xa4,
      0x5e, 0xb3, 0x32, 0x74, 0x0f, 0xc3, 0xd0, 0x86,
      0xc8, 0x8c, 0xf6, 0x79, 0xf1, 0x11, 0xaa, 0x0b,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__GetToolForce_Event__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xb9, 0xfb, 0x3e, 0xda, 0xd4, 0x02, 0xdf, 0xd5,
      0xcf, 0x66, 0xee, 0x0b, 0xde, 0xa0, 0x57, 0x30,
      0x2a, 0x11, 0xad, 0x85, 0x9d, 0x76, 0x43, 0x71,
      0xb9, 0x8b, 0x00, 0x98, 0xdb, 0x23, 0x4f, 0x2c,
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

static char dsr_msgs2__srv__GetToolForce__TYPE_NAME[] = "dsr_msgs2/srv/GetToolForce";
static char builtin_interfaces__msg__Time__TYPE_NAME[] = "builtin_interfaces/msg/Time";
static char dsr_msgs2__srv__GetToolForce_Event__TYPE_NAME[] = "dsr_msgs2/srv/GetToolForce_Event";
static char dsr_msgs2__srv__GetToolForce_Request__TYPE_NAME[] = "dsr_msgs2/srv/GetToolForce_Request";
static char dsr_msgs2__srv__GetToolForce_Response__TYPE_NAME[] = "dsr_msgs2/srv/GetToolForce_Response";
static char service_msgs__msg__ServiceEventInfo__TYPE_NAME[] = "service_msgs/msg/ServiceEventInfo";

// Define type names, field names, and default values
static char dsr_msgs2__srv__GetToolForce__FIELD_NAME__request_message[] = "request_message";
static char dsr_msgs2__srv__GetToolForce__FIELD_NAME__response_message[] = "response_message";
static char dsr_msgs2__srv__GetToolForce__FIELD_NAME__event_message[] = "event_message";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__GetToolForce__FIELDS[] = {
  {
    {dsr_msgs2__srv__GetToolForce__FIELD_NAME__request_message, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__GetToolForce_Request__TYPE_NAME, 34, 34},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetToolForce__FIELD_NAME__response_message, 16, 16},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__GetToolForce_Response__TYPE_NAME, 35, 35},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetToolForce__FIELD_NAME__event_message, 13, 13},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__GetToolForce_Event__TYPE_NAME, 32, 32},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__GetToolForce__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetToolForce_Event__TYPE_NAME, 32, 32},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetToolForce_Request__TYPE_NAME, 34, 34},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetToolForce_Response__TYPE_NAME, 35, 35},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__GetToolForce__get_type_description(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__GetToolForce__TYPE_NAME, 26, 26},
      {dsr_msgs2__srv__GetToolForce__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__GetToolForce__REFERENCED_TYPE_DESCRIPTIONS, 5, 5},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__GetToolForce_Event__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__GetToolForce_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[3].fields = dsr_msgs2__srv__GetToolForce_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[4].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__GetToolForce_Request__FIELD_NAME__ref[] = "ref";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__GetToolForce_Request__FIELDS[] = {
  {
    {dsr_msgs2__srv__GetToolForce_Request__FIELD_NAME__ref, 3, 3},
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
dsr_msgs2__srv__GetToolForce_Request__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__GetToolForce_Request__TYPE_NAME, 34, 34},
      {dsr_msgs2__srv__GetToolForce_Request__FIELDS, 1, 1},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__GetToolForce_Response__FIELD_NAME__tool_force[] = "tool_force";
static char dsr_msgs2__srv__GetToolForce_Response__FIELD_NAME__success[] = "success";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__GetToolForce_Response__FIELDS[] = {
  {
    {dsr_msgs2__srv__GetToolForce_Response__FIELD_NAME__tool_force, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetToolForce_Response__FIELD_NAME__success, 7, 7},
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
dsr_msgs2__srv__GetToolForce_Response__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__GetToolForce_Response__TYPE_NAME, 35, 35},
      {dsr_msgs2__srv__GetToolForce_Response__FIELDS, 2, 2},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__GetToolForce_Event__FIELD_NAME__info[] = "info";
static char dsr_msgs2__srv__GetToolForce_Event__FIELD_NAME__request[] = "request";
static char dsr_msgs2__srv__GetToolForce_Event__FIELD_NAME__response[] = "response";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__GetToolForce_Event__FIELDS[] = {
  {
    {dsr_msgs2__srv__GetToolForce_Event__FIELD_NAME__info, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetToolForce_Event__FIELD_NAME__request, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__GetToolForce_Request__TYPE_NAME, 34, 34},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetToolForce_Event__FIELD_NAME__response, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__GetToolForce_Response__TYPE_NAME, 35, 35},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__GetToolForce_Event__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetToolForce_Request__TYPE_NAME, 34, 34},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetToolForce_Response__TYPE_NAME, 35, 35},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__GetToolForce_Event__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__GetToolForce_Event__TYPE_NAME, 32, 32},
      {dsr_msgs2__srv__GetToolForce_Event__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__GetToolForce_Event__REFERENCED_TYPE_DESCRIPTIONS, 4, 4},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__GetToolForce_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__GetToolForce_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[3].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "#____________________________________________________________________________________________\n"
  "# get_tool_force(ref)\n"
  "# returns the external force applied to the current tool\n"
  "#____________________________________________________________________________________________\n"
  "# This service returns the external force applied to the current tool based on the ref coordinate. \n"
  "# The force is based on the base coordinate while the moment is based on the tool coordinate.\n"
  "\n"
  "int8       ref               # DR_BASE(0), DR_TOOL(1), DR_WORLD(2)\n"
  "---\n"
  "float64[6] tool_force        # External force applied to the tool\n"
  "bool       success";

static char srv_encoding[] = "srv";
static char implicit_encoding[] = "implicit";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__GetToolForce__get_individual_type_description_source(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__GetToolForce__TYPE_NAME, 26, 26},
    {srv_encoding, 3, 3},
    {toplevel_type_raw_source, 617, 617},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__GetToolForce_Request__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__GetToolForce_Request__TYPE_NAME, 34, 34},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__GetToolForce_Response__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__GetToolForce_Response__TYPE_NAME, 35, 35},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__GetToolForce_Event__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__GetToolForce_Event__TYPE_NAME, 32, 32},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__GetToolForce__get_type_description_sources(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[6];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 6, 6};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__GetToolForce__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__GetToolForce_Event__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__GetToolForce_Request__get_individual_type_description_source(NULL);
    sources[4] = *dsr_msgs2__srv__GetToolForce_Response__get_individual_type_description_source(NULL);
    sources[5] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__GetToolForce_Request__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__GetToolForce_Request__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__GetToolForce_Response__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__GetToolForce_Response__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__GetToolForce_Event__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[5];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 5, 5};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__GetToolForce_Event__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__GetToolForce_Request__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__GetToolForce_Response__get_individual_type_description_source(NULL);
    sources[4] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
