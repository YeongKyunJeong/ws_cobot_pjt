// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:srv/GetLastAlarm.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/srv/detail/get_last_alarm__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__GetLastAlarm__get_type_hash(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x62, 0x21, 0x9b, 0xa6, 0x37, 0x38, 0xaa, 0x35,
      0xa9, 0x5c, 0x97, 0x49, 0x00, 0x1a, 0xd4, 0x10,
      0x2a, 0x12, 0x86, 0x67, 0xf8, 0x68, 0xd9, 0x6f,
      0x83, 0x90, 0xff, 0x2b, 0x3f, 0xf4, 0x9d, 0x6d,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__GetLastAlarm_Request__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x45, 0xf9, 0x2b, 0x1a, 0xd3, 0x82, 0x37, 0xbe,
      0xeb, 0x15, 0xd0, 0x3d, 0x11, 0xbe, 0xde, 0x39,
      0xdf, 0x80, 0xf4, 0x4d, 0xe1, 0x5c, 0xaf, 0x3c,
      0x9f, 0x4f, 0xa3, 0x7d, 0x4e, 0x3b, 0x65, 0x38,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__GetLastAlarm_Response__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xbb, 0xb4, 0x44, 0x9b, 0x00, 0x67, 0x2a, 0x27,
      0xa1, 0xe1, 0xd1, 0xc2, 0x7e, 0x6d, 0x37, 0xa8,
      0xc9, 0x4d, 0x32, 0x79, 0x2f, 0x72, 0xb9, 0x6c,
      0x5e, 0x5b, 0x16, 0x87, 0x7f, 0xb1, 0x28, 0xee,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__GetLastAlarm_Event__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x83, 0x97, 0xd8, 0xa0, 0xe4, 0xb3, 0xbb, 0x73,
      0xfe, 0x32, 0xcd, 0x90, 0x16, 0x76, 0xbe, 0x1e,
      0x90, 0xc3, 0x04, 0xf6, 0x2b, 0xfc, 0xfb, 0x21,
      0x56, 0x98, 0x3d, 0x92, 0xea, 0xf1, 0x45, 0xe5,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types
#include "dsr_msgs2/msg/detail/log_alarm__functions.h"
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
static const rosidl_type_hash_t dsr_msgs2__msg__LogAlarm__EXPECTED_HASH = {1, {
    0x64, 0x9c, 0x5a, 0x50, 0xf6, 0x45, 0x81, 0x09,
    0xdb, 0x38, 0xd0, 0xe3, 0xc3, 0x58, 0x55, 0xb0,
    0xec, 0x0c, 0xd4, 0x1a, 0x00, 0xe7, 0xb4, 0xbf,
    0xcb, 0x31, 0x91, 0xc7, 0xec, 0x1a, 0xb6, 0x4d,
  }};
static const rosidl_type_hash_t service_msgs__msg__ServiceEventInfo__EXPECTED_HASH = {1, {
    0x41, 0xbc, 0xbb, 0xe0, 0x7a, 0x75, 0xc9, 0xb5,
    0x2b, 0xc9, 0x6b, 0xfd, 0x5c, 0x24, 0xd7, 0xf0,
    0xfc, 0x0a, 0x08, 0xc0, 0xcb, 0x79, 0x21, 0xb3,
    0x37, 0x3c, 0x57, 0x32, 0x34, 0x5a, 0x6f, 0x45,
  }};
#endif

static char dsr_msgs2__srv__GetLastAlarm__TYPE_NAME[] = "dsr_msgs2/srv/GetLastAlarm";
static char builtin_interfaces__msg__Time__TYPE_NAME[] = "builtin_interfaces/msg/Time";
static char dsr_msgs2__msg__LogAlarm__TYPE_NAME[] = "dsr_msgs2/msg/LogAlarm";
static char dsr_msgs2__srv__GetLastAlarm_Event__TYPE_NAME[] = "dsr_msgs2/srv/GetLastAlarm_Event";
static char dsr_msgs2__srv__GetLastAlarm_Request__TYPE_NAME[] = "dsr_msgs2/srv/GetLastAlarm_Request";
static char dsr_msgs2__srv__GetLastAlarm_Response__TYPE_NAME[] = "dsr_msgs2/srv/GetLastAlarm_Response";
static char service_msgs__msg__ServiceEventInfo__TYPE_NAME[] = "service_msgs/msg/ServiceEventInfo";

// Define type names, field names, and default values
static char dsr_msgs2__srv__GetLastAlarm__FIELD_NAME__request_message[] = "request_message";
static char dsr_msgs2__srv__GetLastAlarm__FIELD_NAME__response_message[] = "response_message";
static char dsr_msgs2__srv__GetLastAlarm__FIELD_NAME__event_message[] = "event_message";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__GetLastAlarm__FIELDS[] = {
  {
    {dsr_msgs2__srv__GetLastAlarm__FIELD_NAME__request_message, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__GetLastAlarm_Request__TYPE_NAME, 34, 34},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetLastAlarm__FIELD_NAME__response_message, 16, 16},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__GetLastAlarm_Response__TYPE_NAME, 35, 35},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetLastAlarm__FIELD_NAME__event_message, 13, 13},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__GetLastAlarm_Event__TYPE_NAME, 32, 32},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__GetLastAlarm__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__LogAlarm__TYPE_NAME, 22, 22},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetLastAlarm_Event__TYPE_NAME, 32, 32},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetLastAlarm_Request__TYPE_NAME, 34, 34},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetLastAlarm_Response__TYPE_NAME, 35, 35},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__GetLastAlarm__get_type_description(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__GetLastAlarm__TYPE_NAME, 26, 26},
      {dsr_msgs2__srv__GetLastAlarm__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__GetLastAlarm__REFERENCED_TYPE_DESCRIPTIONS, 6, 6},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&dsr_msgs2__msg__LogAlarm__EXPECTED_HASH, dsr_msgs2__msg__LogAlarm__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__msg__LogAlarm__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__GetLastAlarm_Event__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[3].fields = dsr_msgs2__srv__GetLastAlarm_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[4].fields = dsr_msgs2__srv__GetLastAlarm_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[5].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__GetLastAlarm_Request__FIELD_NAME__structure_needs_at_least_one_member[] = "structure_needs_at_least_one_member";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__GetLastAlarm_Request__FIELDS[] = {
  {
    {dsr_msgs2__srv__GetLastAlarm_Request__FIELD_NAME__structure_needs_at_least_one_member, 35, 35},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_UINT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__GetLastAlarm_Request__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__GetLastAlarm_Request__TYPE_NAME, 34, 34},
      {dsr_msgs2__srv__GetLastAlarm_Request__FIELDS, 1, 1},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__GetLastAlarm_Response__FIELD_NAME__log_alarm[] = "log_alarm";
static char dsr_msgs2__srv__GetLastAlarm_Response__FIELD_NAME__success[] = "success";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__GetLastAlarm_Response__FIELDS[] = {
  {
    {dsr_msgs2__srv__GetLastAlarm_Response__FIELD_NAME__log_alarm, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__msg__LogAlarm__TYPE_NAME, 22, 22},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetLastAlarm_Response__FIELD_NAME__success, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_BOOLEAN,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__GetLastAlarm_Response__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {dsr_msgs2__msg__LogAlarm__TYPE_NAME, 22, 22},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__GetLastAlarm_Response__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__GetLastAlarm_Response__TYPE_NAME, 35, 35},
      {dsr_msgs2__srv__GetLastAlarm_Response__FIELDS, 2, 2},
    },
    {dsr_msgs2__srv__GetLastAlarm_Response__REFERENCED_TYPE_DESCRIPTIONS, 1, 1},
  };
  if (!constructed) {
    assert(0 == memcmp(&dsr_msgs2__msg__LogAlarm__EXPECTED_HASH, dsr_msgs2__msg__LogAlarm__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = dsr_msgs2__msg__LogAlarm__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__GetLastAlarm_Event__FIELD_NAME__info[] = "info";
static char dsr_msgs2__srv__GetLastAlarm_Event__FIELD_NAME__request[] = "request";
static char dsr_msgs2__srv__GetLastAlarm_Event__FIELD_NAME__response[] = "response";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__GetLastAlarm_Event__FIELDS[] = {
  {
    {dsr_msgs2__srv__GetLastAlarm_Event__FIELD_NAME__info, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetLastAlarm_Event__FIELD_NAME__request, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__GetLastAlarm_Request__TYPE_NAME, 34, 34},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetLastAlarm_Event__FIELD_NAME__response, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__GetLastAlarm_Response__TYPE_NAME, 35, 35},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__GetLastAlarm_Event__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__msg__LogAlarm__TYPE_NAME, 22, 22},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetLastAlarm_Request__TYPE_NAME, 34, 34},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__GetLastAlarm_Response__TYPE_NAME, 35, 35},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__GetLastAlarm_Event__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__GetLastAlarm_Event__TYPE_NAME, 32, 32},
      {dsr_msgs2__srv__GetLastAlarm_Event__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__GetLastAlarm_Event__REFERENCED_TYPE_DESCRIPTIONS, 5, 5},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&dsr_msgs2__msg__LogAlarm__EXPECTED_HASH, dsr_msgs2__msg__LogAlarm__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__msg__LogAlarm__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__GetLastAlarm_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[3].fields = dsr_msgs2__srv__GetLastAlarm_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[4].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "#____________________________________________________________________________________________\n"
  "# get_last_alarm\n"
  "###Struct.LOG_ARARM\n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "---\n"
  "LogAlarm log_alarm\n"
  "bool        success";

static char srv_encoding[] = "srv";
static char implicit_encoding[] = "implicit";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__GetLastAlarm__get_individual_type_description_source(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__GetLastAlarm__TYPE_NAME, 26, 26},
    {srv_encoding, 3, 3},
    {toplevel_type_raw_source, 268, 268},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__GetLastAlarm_Request__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__GetLastAlarm_Request__TYPE_NAME, 34, 34},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__GetLastAlarm_Response__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__GetLastAlarm_Response__TYPE_NAME, 35, 35},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__GetLastAlarm_Event__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__GetLastAlarm_Event__TYPE_NAME, 32, 32},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__GetLastAlarm__get_type_description_sources(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[7];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 7, 7};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__GetLastAlarm__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__msg__LogAlarm__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__GetLastAlarm_Event__get_individual_type_description_source(NULL);
    sources[4] = *dsr_msgs2__srv__GetLastAlarm_Request__get_individual_type_description_source(NULL);
    sources[5] = *dsr_msgs2__srv__GetLastAlarm_Response__get_individual_type_description_source(NULL);
    sources[6] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__GetLastAlarm_Request__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__GetLastAlarm_Request__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__GetLastAlarm_Response__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[2];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 2, 2};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__GetLastAlarm_Response__get_individual_type_description_source(NULL),
    sources[1] = *dsr_msgs2__msg__LogAlarm__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__GetLastAlarm_Event__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[6];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 6, 6};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__GetLastAlarm_Event__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__msg__LogAlarm__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__GetLastAlarm_Request__get_individual_type_description_source(NULL);
    sources[4] = *dsr_msgs2__srv__GetLastAlarm_Response__get_individual_type_description_source(NULL);
    sources[5] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
