// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:srv/SetRtControlOutput.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/srv/detail/set_rt_control_output__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__SetRtControlOutput__get_type_hash(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xd0, 0x6f, 0xd6, 0x68, 0x0d, 0xf6, 0xfd, 0xf8,
      0x2f, 0x78, 0x8f, 0x23, 0x6c, 0x59, 0x63, 0x8e,
      0xff, 0x57, 0xea, 0x45, 0xe6, 0xb7, 0x6a, 0xca,
      0x1f, 0x6d, 0xd2, 0x8f, 0x3f, 0x0d, 0xe7, 0x32,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__SetRtControlOutput_Request__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x48, 0x5a, 0x28, 0x87, 0xa4, 0xf1, 0x50, 0x95,
      0x09, 0xc9, 0xe3, 0xe3, 0x7f, 0x6a, 0x98, 0x59,
      0x07, 0x81, 0xe6, 0x4d, 0x86, 0xe8, 0xac, 0x95,
      0xf3, 0x30, 0xfb, 0xa5, 0xac, 0x82, 0x78, 0x01,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__SetRtControlOutput_Response__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xf9, 0x57, 0x64, 0x5c, 0xec, 0xa5, 0xf0, 0xe4,
      0x56, 0x97, 0x91, 0x5b, 0x90, 0x40, 0xaf, 0xf4,
      0x6a, 0x12, 0x42, 0x37, 0x7a, 0x02, 0x0a, 0x5e,
      0x34, 0xb3, 0xcd, 0x04, 0xaf, 0x6b, 0xa5, 0xf1,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__SetRtControlOutput_Event__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x75, 0xa2, 0x2f, 0x42, 0x03, 0x8a, 0x82, 0xf3,
      0x8a, 0xaa, 0xb1, 0x55, 0xe7, 0x7f, 0x9a, 0xd3,
      0x81, 0x7b, 0x79, 0xdb, 0x51, 0xb3, 0x7d, 0x35,
      0x5c, 0x25, 0x67, 0x54, 0x57, 0x31, 0x36, 0x8f,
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

static char dsr_msgs2__srv__SetRtControlOutput__TYPE_NAME[] = "dsr_msgs2/srv/SetRtControlOutput";
static char builtin_interfaces__msg__Time__TYPE_NAME[] = "builtin_interfaces/msg/Time";
static char dsr_msgs2__srv__SetRtControlOutput_Event__TYPE_NAME[] = "dsr_msgs2/srv/SetRtControlOutput_Event";
static char dsr_msgs2__srv__SetRtControlOutput_Request__TYPE_NAME[] = "dsr_msgs2/srv/SetRtControlOutput_Request";
static char dsr_msgs2__srv__SetRtControlOutput_Response__TYPE_NAME[] = "dsr_msgs2/srv/SetRtControlOutput_Response";
static char service_msgs__msg__ServiceEventInfo__TYPE_NAME[] = "service_msgs/msg/ServiceEventInfo";

// Define type names, field names, and default values
static char dsr_msgs2__srv__SetRtControlOutput__FIELD_NAME__request_message[] = "request_message";
static char dsr_msgs2__srv__SetRtControlOutput__FIELD_NAME__response_message[] = "response_message";
static char dsr_msgs2__srv__SetRtControlOutput__FIELD_NAME__event_message[] = "event_message";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__SetRtControlOutput__FIELDS[] = {
  {
    {dsr_msgs2__srv__SetRtControlOutput__FIELD_NAME__request_message, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__SetRtControlOutput_Request__TYPE_NAME, 40, 40},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetRtControlOutput__FIELD_NAME__response_message, 16, 16},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__SetRtControlOutput_Response__TYPE_NAME, 41, 41},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetRtControlOutput__FIELD_NAME__event_message, 13, 13},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__SetRtControlOutput_Event__TYPE_NAME, 38, 38},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__SetRtControlOutput__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetRtControlOutput_Event__TYPE_NAME, 38, 38},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetRtControlOutput_Request__TYPE_NAME, 40, 40},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetRtControlOutput_Response__TYPE_NAME, 41, 41},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__SetRtControlOutput__get_type_description(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__SetRtControlOutput__TYPE_NAME, 32, 32},
      {dsr_msgs2__srv__SetRtControlOutput__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__SetRtControlOutput__REFERENCED_TYPE_DESCRIPTIONS, 5, 5},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__SetRtControlOutput_Event__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__SetRtControlOutput_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[3].fields = dsr_msgs2__srv__SetRtControlOutput_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[4].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__SetRtControlOutput_Request__FIELD_NAME__version[] = "version";
static char dsr_msgs2__srv__SetRtControlOutput_Request__FIELD_NAME__period[] = "period";
static char dsr_msgs2__srv__SetRtControlOutput_Request__FIELD_NAME__loss[] = "loss";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__SetRtControlOutput_Request__FIELDS[] = {
  {
    {dsr_msgs2__srv__SetRtControlOutput_Request__FIELD_NAME__version, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_STRING,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetRtControlOutput_Request__FIELD_NAME__period, 6, 6},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetRtControlOutput_Request__FIELD_NAME__loss, 4, 4},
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
dsr_msgs2__srv__SetRtControlOutput_Request__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__SetRtControlOutput_Request__TYPE_NAME, 40, 40},
      {dsr_msgs2__srv__SetRtControlOutput_Request__FIELDS, 3, 3},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__SetRtControlOutput_Response__FIELD_NAME__success[] = "success";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__SetRtControlOutput_Response__FIELDS[] = {
  {
    {dsr_msgs2__srv__SetRtControlOutput_Response__FIELD_NAME__success, 7, 7},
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
dsr_msgs2__srv__SetRtControlOutput_Response__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__SetRtControlOutput_Response__TYPE_NAME, 41, 41},
      {dsr_msgs2__srv__SetRtControlOutput_Response__FIELDS, 1, 1},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__SetRtControlOutput_Event__FIELD_NAME__info[] = "info";
static char dsr_msgs2__srv__SetRtControlOutput_Event__FIELD_NAME__request[] = "request";
static char dsr_msgs2__srv__SetRtControlOutput_Event__FIELD_NAME__response[] = "response";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__SetRtControlOutput_Event__FIELDS[] = {
  {
    {dsr_msgs2__srv__SetRtControlOutput_Event__FIELD_NAME__info, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetRtControlOutput_Event__FIELD_NAME__request, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__SetRtControlOutput_Request__TYPE_NAME, 40, 40},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetRtControlOutput_Event__FIELD_NAME__response, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__SetRtControlOutput_Response__TYPE_NAME, 41, 41},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__SetRtControlOutput_Event__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetRtControlOutput_Request__TYPE_NAME, 40, 40},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetRtControlOutput_Response__TYPE_NAME, 41, 41},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__SetRtControlOutput_Event__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__SetRtControlOutput_Event__TYPE_NAME, 38, 38},
      {dsr_msgs2__srv__SetRtControlOutput_Event__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__SetRtControlOutput_Event__REFERENCED_TYPE_DESCRIPTIONS, 4, 4},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__SetRtControlOutput_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__SetRtControlOutput_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[3].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "#____________________________________________________________________________________________\n"
  "# set_rt_control_output\n"
  "#____________________________________________________________________________________________\n"
  "string     version\n"
  "float64    period\n"
  "int32      loss\n"
  "---\n"
  "bool       success";

static char srv_encoding[] = "srv";
static char implicit_encoding[] = "implicit";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__SetRtControlOutput__get_individual_type_description_source(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__SetRtControlOutput__TYPE_NAME, 32, 32},
    {srv_encoding, 3, 3},
    {toplevel_type_raw_source, 287, 287},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__SetRtControlOutput_Request__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__SetRtControlOutput_Request__TYPE_NAME, 40, 40},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__SetRtControlOutput_Response__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__SetRtControlOutput_Response__TYPE_NAME, 41, 41},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__SetRtControlOutput_Event__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__SetRtControlOutput_Event__TYPE_NAME, 38, 38},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__SetRtControlOutput__get_type_description_sources(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[6];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 6, 6};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__SetRtControlOutput__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__SetRtControlOutput_Event__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__SetRtControlOutput_Request__get_individual_type_description_source(NULL);
    sources[4] = *dsr_msgs2__srv__SetRtControlOutput_Response__get_individual_type_description_source(NULL);
    sources[5] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__SetRtControlOutput_Request__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__SetRtControlOutput_Request__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__SetRtControlOutput_Response__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__SetRtControlOutput_Response__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__SetRtControlOutput_Event__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[5];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 5, 5};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__SetRtControlOutput_Event__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__SetRtControlOutput_Request__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__SetRtControlOutput_Response__get_individual_type_description_source(NULL);
    sources[4] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
