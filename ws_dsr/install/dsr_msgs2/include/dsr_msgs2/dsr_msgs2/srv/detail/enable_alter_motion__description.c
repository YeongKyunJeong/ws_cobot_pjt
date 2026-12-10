// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:srv/EnableAlterMotion.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/srv/detail/enable_alter_motion__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__EnableAlterMotion__get_type_hash(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x00, 0x75, 0x70, 0x08, 0x86, 0x1f, 0xa7, 0xea,
      0xb5, 0x81, 0xde, 0x11, 0xd1, 0x49, 0x5d, 0x51,
      0x55, 0x6d, 0xbd, 0xd7, 0xfb, 0x03, 0x32, 0x85,
      0xde, 0xd3, 0xe3, 0x70, 0xab, 0xfa, 0x85, 0xf1,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__EnableAlterMotion_Request__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xef, 0x57, 0x71, 0x25, 0xa5, 0x27, 0xfb, 0x4f,
      0x6f, 0x15, 0xee, 0x0a, 0x20, 0x62, 0xfd, 0x50,
      0xf4, 0x62, 0xe7, 0xae, 0x72, 0x07, 0x87, 0x92,
      0x11, 0xa4, 0x64, 0xda, 0xad, 0xa6, 0x74, 0x00,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__EnableAlterMotion_Response__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xaf, 0x01, 0xf9, 0xdd, 0xa4, 0xe0, 0x43, 0xec,
      0x00, 0x5b, 0x83, 0x08, 0x8a, 0x05, 0x47, 0x47,
      0x88, 0x8b, 0xeb, 0xa6, 0x18, 0x25, 0xcf, 0x7e,
      0x14, 0xdd, 0x73, 0x9d, 0xa5, 0x09, 0x1c, 0x0c,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__EnableAlterMotion_Event__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x71, 0x3d, 0xef, 0x00, 0x9c, 0x4f, 0x39, 0x5d,
      0xc9, 0x0b, 0xd2, 0x92, 0x0c, 0x2c, 0x5e, 0x8c,
      0x6b, 0xda, 0xf7, 0x94, 0xb4, 0x12, 0x85, 0xb4,
      0x76, 0x20, 0x36, 0x3f, 0x66, 0x4b, 0xbf, 0xb0,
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

static char dsr_msgs2__srv__EnableAlterMotion__TYPE_NAME[] = "dsr_msgs2/srv/EnableAlterMotion";
static char builtin_interfaces__msg__Time__TYPE_NAME[] = "builtin_interfaces/msg/Time";
static char dsr_msgs2__srv__EnableAlterMotion_Event__TYPE_NAME[] = "dsr_msgs2/srv/EnableAlterMotion_Event";
static char dsr_msgs2__srv__EnableAlterMotion_Request__TYPE_NAME[] = "dsr_msgs2/srv/EnableAlterMotion_Request";
static char dsr_msgs2__srv__EnableAlterMotion_Response__TYPE_NAME[] = "dsr_msgs2/srv/EnableAlterMotion_Response";
static char service_msgs__msg__ServiceEventInfo__TYPE_NAME[] = "service_msgs/msg/ServiceEventInfo";

// Define type names, field names, and default values
static char dsr_msgs2__srv__EnableAlterMotion__FIELD_NAME__request_message[] = "request_message";
static char dsr_msgs2__srv__EnableAlterMotion__FIELD_NAME__response_message[] = "response_message";
static char dsr_msgs2__srv__EnableAlterMotion__FIELD_NAME__event_message[] = "event_message";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__EnableAlterMotion__FIELDS[] = {
  {
    {dsr_msgs2__srv__EnableAlterMotion__FIELD_NAME__request_message, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__EnableAlterMotion_Request__TYPE_NAME, 39, 39},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__EnableAlterMotion__FIELD_NAME__response_message, 16, 16},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__EnableAlterMotion_Response__TYPE_NAME, 40, 40},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__EnableAlterMotion__FIELD_NAME__event_message, 13, 13},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__EnableAlterMotion_Event__TYPE_NAME, 37, 37},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__EnableAlterMotion__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__EnableAlterMotion_Event__TYPE_NAME, 37, 37},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__EnableAlterMotion_Request__TYPE_NAME, 39, 39},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__EnableAlterMotion_Response__TYPE_NAME, 40, 40},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__EnableAlterMotion__get_type_description(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__EnableAlterMotion__TYPE_NAME, 31, 31},
      {dsr_msgs2__srv__EnableAlterMotion__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__EnableAlterMotion__REFERENCED_TYPE_DESCRIPTIONS, 5, 5},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__EnableAlterMotion_Event__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__EnableAlterMotion_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[3].fields = dsr_msgs2__srv__EnableAlterMotion_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[4].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__EnableAlterMotion_Request__FIELD_NAME__n[] = "n";
static char dsr_msgs2__srv__EnableAlterMotion_Request__FIELD_NAME__mode[] = "mode";
static char dsr_msgs2__srv__EnableAlterMotion_Request__FIELD_NAME__ref[] = "ref";
static char dsr_msgs2__srv__EnableAlterMotion_Request__FIELD_NAME__limit_dpos[] = "limit_dpos";
static char dsr_msgs2__srv__EnableAlterMotion_Request__FIELD_NAME__limit_dpos_per[] = "limit_dpos_per";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__EnableAlterMotion_Request__FIELDS[] = {
  {
    {dsr_msgs2__srv__EnableAlterMotion_Request__FIELD_NAME__n, 1, 1},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT32,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__EnableAlterMotion_Request__FIELD_NAME__mode, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__EnableAlterMotion_Request__FIELD_NAME__ref, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__EnableAlterMotion_Request__FIELD_NAME__limit_dpos, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__EnableAlterMotion_Request__FIELD_NAME__limit_dpos_per, 14, 14},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__EnableAlterMotion_Request__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__EnableAlterMotion_Request__TYPE_NAME, 39, 39},
      {dsr_msgs2__srv__EnableAlterMotion_Request__FIELDS, 5, 5},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__EnableAlterMotion_Response__FIELD_NAME__success[] = "success";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__EnableAlterMotion_Response__FIELDS[] = {
  {
    {dsr_msgs2__srv__EnableAlterMotion_Response__FIELD_NAME__success, 7, 7},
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
dsr_msgs2__srv__EnableAlterMotion_Response__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__EnableAlterMotion_Response__TYPE_NAME, 40, 40},
      {dsr_msgs2__srv__EnableAlterMotion_Response__FIELDS, 1, 1},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__EnableAlterMotion_Event__FIELD_NAME__info[] = "info";
static char dsr_msgs2__srv__EnableAlterMotion_Event__FIELD_NAME__request[] = "request";
static char dsr_msgs2__srv__EnableAlterMotion_Event__FIELD_NAME__response[] = "response";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__EnableAlterMotion_Event__FIELDS[] = {
  {
    {dsr_msgs2__srv__EnableAlterMotion_Event__FIELD_NAME__info, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__EnableAlterMotion_Event__FIELD_NAME__request, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__EnableAlterMotion_Request__TYPE_NAME, 39, 39},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__EnableAlterMotion_Event__FIELD_NAME__response, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__EnableAlterMotion_Response__TYPE_NAME, 40, 40},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__EnableAlterMotion_Event__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__EnableAlterMotion_Request__TYPE_NAME, 39, 39},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__EnableAlterMotion_Response__TYPE_NAME, 40, 40},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__EnableAlterMotion_Event__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__EnableAlterMotion_Event__TYPE_NAME, 37, 37},
      {dsr_msgs2__srv__EnableAlterMotion_Event__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__EnableAlterMotion_Event__REFERENCED_TYPE_DESCRIPTIONS, 4, 4},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__EnableAlterMotion_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__EnableAlterMotion_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[3].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "#____________________________________________________________________________________________\n"
  "# enable_alter_motion  \n"
  "# \n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "int32      n                 # Cycle time number \n"
  "int8       mode              # DR_DPOS(0) : accumulation amount, DR_DVEL(1) : increment amount \n"
  "int8       ref               # DR_BASE(0), DR_TOOL(1), DR_WORLD(2), user coord(101~200) \n"
  "                             # <ref is only available in M2.40 or later> \n"
  "float64[2] limit_dpos        # First value : limitation of position[mm], Second value : limitation of orientation[deg]\n"
  "float64[2] limit_dpos_per    # First value : limitation of position[mm], Second value : limitation of orientation[deg]\n"
  "\n"
  "---\n"
  "bool success";

static char srv_encoding[] = "srv";
static char implicit_encoding[] = "implicit";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__EnableAlterMotion__get_individual_type_description_source(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__EnableAlterMotion__TYPE_NAME, 31, 31},
    {srv_encoding, 3, 3},
    {toplevel_type_raw_source, 781, 781},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__EnableAlterMotion_Request__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__EnableAlterMotion_Request__TYPE_NAME, 39, 39},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__EnableAlterMotion_Response__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__EnableAlterMotion_Response__TYPE_NAME, 40, 40},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__EnableAlterMotion_Event__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__EnableAlterMotion_Event__TYPE_NAME, 37, 37},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__EnableAlterMotion__get_type_description_sources(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[6];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 6, 6};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__EnableAlterMotion__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__EnableAlterMotion_Event__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__EnableAlterMotion_Request__get_individual_type_description_source(NULL);
    sources[4] = *dsr_msgs2__srv__EnableAlterMotion_Response__get_individual_type_description_source(NULL);
    sources[5] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__EnableAlterMotion_Request__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__EnableAlterMotion_Request__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__EnableAlterMotion_Response__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__EnableAlterMotion_Response__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__EnableAlterMotion_Event__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[5];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 5, 5};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__EnableAlterMotion_Event__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__EnableAlterMotion_Request__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__EnableAlterMotion_Response__get_individual_type_description_source(NULL);
    sources[4] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
