// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:srv/SetSingularityHandling.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/srv/detail/set_singularity_handling__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__SetSingularityHandling__get_type_hash(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x70, 0xe5, 0x71, 0xfd, 0x54, 0xcf, 0x69, 0xe4,
      0xd2, 0xca, 0x2d, 0xa1, 0xc8, 0x02, 0x82, 0xb5,
      0x32, 0xf0, 0x9a, 0x0f, 0xb5, 0x09, 0xa3, 0xc3,
      0xe7, 0x88, 0xca, 0x8b, 0x88, 0x1b, 0x0a, 0xbb,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__SetSingularityHandling_Request__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xe5, 0x26, 0x8c, 0x18, 0x5e, 0x2d, 0xe5, 0xe7,
      0x20, 0x72, 0x31, 0xbd, 0xef, 0x6b, 0x10, 0xbb,
      0x2a, 0x5d, 0x87, 0x4a, 0xb1, 0xa8, 0x85, 0x9a,
      0xb9, 0xdd, 0x4a, 0x4e, 0xea, 0x11, 0xdf, 0xf1,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__SetSingularityHandling_Response__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x97, 0xfb, 0xee, 0x14, 0x0c, 0x64, 0xa3, 0x1d,
      0x0c, 0x43, 0xad, 0x9b, 0x4c, 0x67, 0x84, 0xf8,
      0x50, 0x3b, 0xcd, 0xcc, 0x26, 0xcf, 0xbb, 0x3e,
      0x37, 0x5a, 0x31, 0xf7, 0xfc, 0x09, 0x78, 0x81,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__SetSingularityHandling_Event__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x1f, 0xae, 0x86, 0x93, 0x68, 0x17, 0xdb, 0xb5,
      0x36, 0x32, 0xa4, 0x32, 0x51, 0x08, 0xeb, 0xf5,
      0x3a, 0xdd, 0xc8, 0xc6, 0x15, 0x44, 0xb4, 0xaf,
      0xe6, 0xf9, 0x47, 0x5c, 0x18, 0x99, 0x75, 0x93,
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

static char dsr_msgs2__srv__SetSingularityHandling__TYPE_NAME[] = "dsr_msgs2/srv/SetSingularityHandling";
static char builtin_interfaces__msg__Time__TYPE_NAME[] = "builtin_interfaces/msg/Time";
static char dsr_msgs2__srv__SetSingularityHandling_Event__TYPE_NAME[] = "dsr_msgs2/srv/SetSingularityHandling_Event";
static char dsr_msgs2__srv__SetSingularityHandling_Request__TYPE_NAME[] = "dsr_msgs2/srv/SetSingularityHandling_Request";
static char dsr_msgs2__srv__SetSingularityHandling_Response__TYPE_NAME[] = "dsr_msgs2/srv/SetSingularityHandling_Response";
static char service_msgs__msg__ServiceEventInfo__TYPE_NAME[] = "service_msgs/msg/ServiceEventInfo";

// Define type names, field names, and default values
static char dsr_msgs2__srv__SetSingularityHandling__FIELD_NAME__request_message[] = "request_message";
static char dsr_msgs2__srv__SetSingularityHandling__FIELD_NAME__response_message[] = "response_message";
static char dsr_msgs2__srv__SetSingularityHandling__FIELD_NAME__event_message[] = "event_message";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__SetSingularityHandling__FIELDS[] = {
  {
    {dsr_msgs2__srv__SetSingularityHandling__FIELD_NAME__request_message, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__SetSingularityHandling_Request__TYPE_NAME, 44, 44},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetSingularityHandling__FIELD_NAME__response_message, 16, 16},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__SetSingularityHandling_Response__TYPE_NAME, 45, 45},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetSingularityHandling__FIELD_NAME__event_message, 13, 13},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__SetSingularityHandling_Event__TYPE_NAME, 42, 42},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__SetSingularityHandling__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetSingularityHandling_Event__TYPE_NAME, 42, 42},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetSingularityHandling_Request__TYPE_NAME, 44, 44},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetSingularityHandling_Response__TYPE_NAME, 45, 45},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__SetSingularityHandling__get_type_description(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__SetSingularityHandling__TYPE_NAME, 36, 36},
      {dsr_msgs2__srv__SetSingularityHandling__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__SetSingularityHandling__REFERENCED_TYPE_DESCRIPTIONS, 5, 5},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__SetSingularityHandling_Event__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__SetSingularityHandling_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[3].fields = dsr_msgs2__srv__SetSingularityHandling_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[4].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__SetSingularityHandling_Request__FIELD_NAME__mode[] = "mode";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__SetSingularityHandling_Request__FIELDS[] = {
  {
    {dsr_msgs2__srv__SetSingularityHandling_Request__FIELD_NAME__mode, 4, 4},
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
dsr_msgs2__srv__SetSingularityHandling_Request__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__SetSingularityHandling_Request__TYPE_NAME, 44, 44},
      {dsr_msgs2__srv__SetSingularityHandling_Request__FIELDS, 1, 1},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__SetSingularityHandling_Response__FIELD_NAME__success[] = "success";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__SetSingularityHandling_Response__FIELDS[] = {
  {
    {dsr_msgs2__srv__SetSingularityHandling_Response__FIELD_NAME__success, 7, 7},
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
dsr_msgs2__srv__SetSingularityHandling_Response__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__SetSingularityHandling_Response__TYPE_NAME, 45, 45},
      {dsr_msgs2__srv__SetSingularityHandling_Response__FIELDS, 1, 1},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__SetSingularityHandling_Event__FIELD_NAME__info[] = "info";
static char dsr_msgs2__srv__SetSingularityHandling_Event__FIELD_NAME__request[] = "request";
static char dsr_msgs2__srv__SetSingularityHandling_Event__FIELD_NAME__response[] = "response";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__SetSingularityHandling_Event__FIELDS[] = {
  {
    {dsr_msgs2__srv__SetSingularityHandling_Event__FIELD_NAME__info, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetSingularityHandling_Event__FIELD_NAME__request, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__SetSingularityHandling_Request__TYPE_NAME, 44, 44},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetSingularityHandling_Event__FIELD_NAME__response, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__SetSingularityHandling_Response__TYPE_NAME, 45, 45},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__SetSingularityHandling_Event__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetSingularityHandling_Request__TYPE_NAME, 44, 44},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__SetSingularityHandling_Response__TYPE_NAME, 45, 45},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__SetSingularityHandling_Event__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__SetSingularityHandling_Event__TYPE_NAME, 42, 42},
      {dsr_msgs2__srv__SetSingularityHandling_Event__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__SetSingularityHandling_Event__REFERENCED_TYPE_DESCRIPTIONS, 4, 4},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__SetSingularityHandling_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__SetSingularityHandling_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[3].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "#____________________________________________________________________________________________\n"
  "# set_singularity_handling\n"
  "# \n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "int8       mode         # DR_AVOID(0)     : Automatic avoidance mode\n"
  "                        # DR_TASK_STOP(1) : Deceleration/ Warning/ Task termination\n"
  "                        # DR_VAR_VEL(2)   : Variable velocity mode\n"
  "\n"
  "---\n"
  "bool success";

static char srv_encoding[] = "srv";
static char implicit_encoding[] = "implicit";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__SetSingularityHandling__get_individual_type_description_source(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__SetSingularityHandling__TYPE_NAME, 36, 36},
    {srv_encoding, 3, 3},
    {toplevel_type_raw_source, 457, 457},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__SetSingularityHandling_Request__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__SetSingularityHandling_Request__TYPE_NAME, 44, 44},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__SetSingularityHandling_Response__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__SetSingularityHandling_Response__TYPE_NAME, 45, 45},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__SetSingularityHandling_Event__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__SetSingularityHandling_Event__TYPE_NAME, 42, 42},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__SetSingularityHandling__get_type_description_sources(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[6];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 6, 6};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__SetSingularityHandling__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__SetSingularityHandling_Event__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__SetSingularityHandling_Request__get_individual_type_description_source(NULL);
    sources[4] = *dsr_msgs2__srv__SetSingularityHandling_Response__get_individual_type_description_source(NULL);
    sources[5] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__SetSingularityHandling_Request__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__SetSingularityHandling_Request__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__SetSingularityHandling_Response__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__SetSingularityHandling_Response__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__SetSingularityHandling_Event__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[5];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 5, 5};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__SetSingularityHandling_Event__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__SetSingularityHandling_Request__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__SetSingularityHandling_Response__get_individual_type_description_source(NULL);
    sources[4] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
