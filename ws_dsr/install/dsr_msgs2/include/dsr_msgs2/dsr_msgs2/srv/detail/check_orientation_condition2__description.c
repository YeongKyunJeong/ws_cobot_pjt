// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:srv/CheckOrientationCondition2.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/srv/detail/check_orientation_condition2__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__CheckOrientationCondition2__get_type_hash(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x17, 0x34, 0x90, 0x64, 0x4e, 0xec, 0xb4, 0x10,
      0x07, 0x82, 0x25, 0x3d, 0xab, 0x4e, 0x36, 0x7c,
      0xda, 0x7a, 0x72, 0x61, 0x21, 0x10, 0x68, 0xfd,
      0xc1, 0x6c, 0x97, 0xe5, 0x3c, 0x44, 0x6b, 0xae,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__CheckOrientationCondition2_Request__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xa0, 0xfd, 0x9a, 0xe8, 0x0f, 0xcc, 0x29, 0xdd,
      0x2d, 0xb6, 0x86, 0x6f, 0xcc, 0xbc, 0xdf, 0x93,
      0xf8, 0xaf, 0x38, 0x4d, 0xa4, 0xbe, 0x91, 0xe7,
      0x4d, 0xdf, 0x25, 0xa7, 0xb7, 0xac, 0xe7, 0x41,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__CheckOrientationCondition2_Response__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xcf, 0x7f, 0xce, 0x5a, 0x3e, 0x55, 0x84, 0xce,
      0x2b, 0x67, 0xec, 0x6a, 0xea, 0xc9, 0x62, 0x84,
      0x26, 0x4c, 0x45, 0x1c, 0x0f, 0x42, 0x24, 0x63,
      0xce, 0x40, 0x2c, 0xc4, 0xe0, 0x97, 0x20, 0x3e,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__CheckOrientationCondition2_Event__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x19, 0x01, 0xaf, 0x5c, 0x6d, 0x01, 0xaa, 0xca,
      0xc5, 0x40, 0xe4, 0x6c, 0xb9, 0x66, 0x3b, 0x23,
      0xfb, 0xb5, 0xb0, 0x55, 0x58, 0x39, 0x3e, 0x95,
      0x19, 0x25, 0x99, 0x13, 0xfb, 0xe6, 0x8d, 0x6e,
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

static char dsr_msgs2__srv__CheckOrientationCondition2__TYPE_NAME[] = "dsr_msgs2/srv/CheckOrientationCondition2";
static char builtin_interfaces__msg__Time__TYPE_NAME[] = "builtin_interfaces/msg/Time";
static char dsr_msgs2__srv__CheckOrientationCondition2_Event__TYPE_NAME[] = "dsr_msgs2/srv/CheckOrientationCondition2_Event";
static char dsr_msgs2__srv__CheckOrientationCondition2_Request__TYPE_NAME[] = "dsr_msgs2/srv/CheckOrientationCondition2_Request";
static char dsr_msgs2__srv__CheckOrientationCondition2_Response__TYPE_NAME[] = "dsr_msgs2/srv/CheckOrientationCondition2_Response";
static char service_msgs__msg__ServiceEventInfo__TYPE_NAME[] = "service_msgs/msg/ServiceEventInfo";

// Define type names, field names, and default values
static char dsr_msgs2__srv__CheckOrientationCondition2__FIELD_NAME__request_message[] = "request_message";
static char dsr_msgs2__srv__CheckOrientationCondition2__FIELD_NAME__response_message[] = "response_message";
static char dsr_msgs2__srv__CheckOrientationCondition2__FIELD_NAME__event_message[] = "event_message";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__CheckOrientationCondition2__FIELDS[] = {
  {
    {dsr_msgs2__srv__CheckOrientationCondition2__FIELD_NAME__request_message, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__CheckOrientationCondition2_Request__TYPE_NAME, 48, 48},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__CheckOrientationCondition2__FIELD_NAME__response_message, 16, 16},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__CheckOrientationCondition2_Response__TYPE_NAME, 49, 49},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__CheckOrientationCondition2__FIELD_NAME__event_message, 13, 13},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__CheckOrientationCondition2_Event__TYPE_NAME, 46, 46},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__CheckOrientationCondition2__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Event__TYPE_NAME, 46, 46},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Request__TYPE_NAME, 48, 48},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Response__TYPE_NAME, 49, 49},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__CheckOrientationCondition2__get_type_description(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__CheckOrientationCondition2__TYPE_NAME, 40, 40},
      {dsr_msgs2__srv__CheckOrientationCondition2__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__CheckOrientationCondition2__REFERENCED_TYPE_DESCRIPTIONS, 5, 5},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__CheckOrientationCondition2_Event__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__CheckOrientationCondition2_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[3].fields = dsr_msgs2__srv__CheckOrientationCondition2_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[4].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__CheckOrientationCondition2_Request__FIELD_NAME__axis[] = "axis";
static char dsr_msgs2__srv__CheckOrientationCondition2_Request__FIELD_NAME__min[] = "min";
static char dsr_msgs2__srv__CheckOrientationCondition2_Request__FIELD_NAME__max[] = "max";
static char dsr_msgs2__srv__CheckOrientationCondition2_Request__FIELD_NAME__ref[] = "ref";
static char dsr_msgs2__srv__CheckOrientationCondition2_Request__FIELD_NAME__mode[] = "mode";
static char dsr_msgs2__srv__CheckOrientationCondition2_Request__FIELD_NAME__pos[] = "pos";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__CheckOrientationCondition2_Request__FIELDS[] = {
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Request__FIELD_NAME__axis, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Request__FIELD_NAME__min, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Request__FIELD_NAME__max, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Request__FIELD_NAME__ref, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Request__FIELD_NAME__mode, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Request__FIELD_NAME__pos, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      6,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__CheckOrientationCondition2_Request__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__CheckOrientationCondition2_Request__TYPE_NAME, 48, 48},
      {dsr_msgs2__srv__CheckOrientationCondition2_Request__FIELDS, 6, 6},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__CheckOrientationCondition2_Response__FIELD_NAME__success[] = "success";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__CheckOrientationCondition2_Response__FIELDS[] = {
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Response__FIELD_NAME__success, 7, 7},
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
dsr_msgs2__srv__CheckOrientationCondition2_Response__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__CheckOrientationCondition2_Response__TYPE_NAME, 49, 49},
      {dsr_msgs2__srv__CheckOrientationCondition2_Response__FIELDS, 1, 1},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__CheckOrientationCondition2_Event__FIELD_NAME__info[] = "info";
static char dsr_msgs2__srv__CheckOrientationCondition2_Event__FIELD_NAME__request[] = "request";
static char dsr_msgs2__srv__CheckOrientationCondition2_Event__FIELD_NAME__response[] = "response";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__CheckOrientationCondition2_Event__FIELDS[] = {
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Event__FIELD_NAME__info, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Event__FIELD_NAME__request, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__CheckOrientationCondition2_Request__TYPE_NAME, 48, 48},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Event__FIELD_NAME__response, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__CheckOrientationCondition2_Response__TYPE_NAME, 49, 49},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__CheckOrientationCondition2_Event__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Request__TYPE_NAME, 48, 48},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__CheckOrientationCondition2_Response__TYPE_NAME, 49, 49},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__CheckOrientationCondition2_Event__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__CheckOrientationCondition2_Event__TYPE_NAME, 46, 46},
      {dsr_msgs2__srv__CheckOrientationCondition2_Event__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__CheckOrientationCondition2_Event__REFERENCED_TYPE_DESCRIPTIONS, 4, 4},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__CheckOrientationCondition2_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__CheckOrientationCondition2_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[3].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "#____________________________________________________________________________________________\n"
  "# check_orientation_condition(axis, min, max, ref, mod, pos)  \n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "int8       axis              # DR_AXIS_A(10), DR_AXIS_B(11), DR_AXIS_C(12) \n"
  "float64    min               # minimum value  \n"
  "float64    max               # maximum value  \n"
  "int8       ref  #= 0         # DR_BASE(0), DR_TOOL(1), DR_WORLD(2), user_coordinate(101~200)\n"
  "                             # <DR_WORLD is only available in M2.40 or later> \n"
  "int8       mode #= 1         # DR_MV_MOD_REL(1)\n"
  "float64[6] pos               # task pos(pos)  \n"
  "---\n"
  "bool success                 # True or False";

static char srv_encoding[] = "srv";
static char implicit_encoding[] = "implicit";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__CheckOrientationCondition2__get_individual_type_description_source(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__CheckOrientationCondition2__TYPE_NAME, 40, 40},
    {srv_encoding, 3, 3},
    {toplevel_type_raw_source, 737, 737},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__CheckOrientationCondition2_Request__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__CheckOrientationCondition2_Request__TYPE_NAME, 48, 48},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__CheckOrientationCondition2_Response__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__CheckOrientationCondition2_Response__TYPE_NAME, 49, 49},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__CheckOrientationCondition2_Event__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__CheckOrientationCondition2_Event__TYPE_NAME, 46, 46},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__CheckOrientationCondition2__get_type_description_sources(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[6];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 6, 6};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__CheckOrientationCondition2__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__CheckOrientationCondition2_Event__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__CheckOrientationCondition2_Request__get_individual_type_description_source(NULL);
    sources[4] = *dsr_msgs2__srv__CheckOrientationCondition2_Response__get_individual_type_description_source(NULL);
    sources[5] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__CheckOrientationCondition2_Request__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__CheckOrientationCondition2_Request__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__CheckOrientationCondition2_Response__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__CheckOrientationCondition2_Response__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__CheckOrientationCondition2_Event__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[5];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 5, 5};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__CheckOrientationCondition2_Event__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__CheckOrientationCondition2_Request__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__CheckOrientationCondition2_Response__get_individual_type_description_source(NULL);
    sources[4] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
