// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:srv/ChangeCollisionSensitivity.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/srv/detail/change_collision_sensitivity__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__ChangeCollisionSensitivity__get_type_hash(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xf3, 0xba, 0xc8, 0x2f, 0x19, 0x1f, 0x88, 0x1e,
      0x13, 0xef, 0xab, 0xd5, 0x49, 0x72, 0x34, 0x53,
      0x5f, 0x61, 0x4d, 0x46, 0xbb, 0x38, 0xec, 0x6b,
      0x37, 0x73, 0x6a, 0x64, 0x95, 0x98, 0x9e, 0x4f,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__ChangeCollisionSensitivity_Request__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x0a, 0x01, 0x92, 0xf9, 0x09, 0xf7, 0x6d, 0xcb,
      0x0c, 0x56, 0xc9, 0xab, 0x15, 0xeb, 0x4d, 0xc8,
      0x2e, 0x43, 0xc2, 0x50, 0x01, 0xaa, 0x34, 0x71,
      0xaf, 0xdc, 0xde, 0x65, 0xb9, 0xfc, 0xa0, 0x1a,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__ChangeCollisionSensitivity_Response__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xe5, 0xab, 0x02, 0xaa, 0x19, 0xde, 0xe2, 0xd1,
      0xd7, 0x94, 0x04, 0x20, 0xb9, 0xc8, 0x78, 0x4f,
      0x5f, 0xca, 0x1e, 0xa6, 0xb3, 0x23, 0xb1, 0x73,
      0x12, 0x38, 0x97, 0x3e, 0x98, 0x45, 0xcc, 0x20,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__ChangeCollisionSensitivity_Event__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x43, 0x36, 0xb8, 0x97, 0x8b, 0xea, 0xb7, 0x1b,
      0x54, 0x2a, 0x37, 0x38, 0x04, 0x5f, 0x3b, 0x88,
      0x77, 0x5f, 0xd6, 0xad, 0x8c, 0xfd, 0xac, 0x47,
      0x1c, 0x0a, 0x5e, 0xde, 0xdb, 0x60, 0x43, 0xa2,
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

static char dsr_msgs2__srv__ChangeCollisionSensitivity__TYPE_NAME[] = "dsr_msgs2/srv/ChangeCollisionSensitivity";
static char builtin_interfaces__msg__Time__TYPE_NAME[] = "builtin_interfaces/msg/Time";
static char dsr_msgs2__srv__ChangeCollisionSensitivity_Event__TYPE_NAME[] = "dsr_msgs2/srv/ChangeCollisionSensitivity_Event";
static char dsr_msgs2__srv__ChangeCollisionSensitivity_Request__TYPE_NAME[] = "dsr_msgs2/srv/ChangeCollisionSensitivity_Request";
static char dsr_msgs2__srv__ChangeCollisionSensitivity_Response__TYPE_NAME[] = "dsr_msgs2/srv/ChangeCollisionSensitivity_Response";
static char service_msgs__msg__ServiceEventInfo__TYPE_NAME[] = "service_msgs/msg/ServiceEventInfo";

// Define type names, field names, and default values
static char dsr_msgs2__srv__ChangeCollisionSensitivity__FIELD_NAME__request_message[] = "request_message";
static char dsr_msgs2__srv__ChangeCollisionSensitivity__FIELD_NAME__response_message[] = "response_message";
static char dsr_msgs2__srv__ChangeCollisionSensitivity__FIELD_NAME__event_message[] = "event_message";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__ChangeCollisionSensitivity__FIELDS[] = {
  {
    {dsr_msgs2__srv__ChangeCollisionSensitivity__FIELD_NAME__request_message, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__ChangeCollisionSensitivity_Request__TYPE_NAME, 48, 48},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__ChangeCollisionSensitivity__FIELD_NAME__response_message, 16, 16},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__ChangeCollisionSensitivity_Response__TYPE_NAME, 49, 49},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__ChangeCollisionSensitivity__FIELD_NAME__event_message, 13, 13},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__ChangeCollisionSensitivity_Event__TYPE_NAME, 46, 46},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__ChangeCollisionSensitivity__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__ChangeCollisionSensitivity_Event__TYPE_NAME, 46, 46},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__ChangeCollisionSensitivity_Request__TYPE_NAME, 48, 48},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__ChangeCollisionSensitivity_Response__TYPE_NAME, 49, 49},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__ChangeCollisionSensitivity__get_type_description(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__ChangeCollisionSensitivity__TYPE_NAME, 40, 40},
      {dsr_msgs2__srv__ChangeCollisionSensitivity__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__ChangeCollisionSensitivity__REFERENCED_TYPE_DESCRIPTIONS, 5, 5},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__ChangeCollisionSensitivity_Event__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__ChangeCollisionSensitivity_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[3].fields = dsr_msgs2__srv__ChangeCollisionSensitivity_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[4].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__ChangeCollisionSensitivity_Request__FIELD_NAME__sensitivity[] = "sensitivity";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__ChangeCollisionSensitivity_Request__FIELDS[] = {
  {
    {dsr_msgs2__srv__ChangeCollisionSensitivity_Request__FIELD_NAME__sensitivity, 11, 11},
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
dsr_msgs2__srv__ChangeCollisionSensitivity_Request__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__ChangeCollisionSensitivity_Request__TYPE_NAME, 48, 48},
      {dsr_msgs2__srv__ChangeCollisionSensitivity_Request__FIELDS, 1, 1},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__ChangeCollisionSensitivity_Response__FIELD_NAME__success[] = "success";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__ChangeCollisionSensitivity_Response__FIELDS[] = {
  {
    {dsr_msgs2__srv__ChangeCollisionSensitivity_Response__FIELD_NAME__success, 7, 7},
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
dsr_msgs2__srv__ChangeCollisionSensitivity_Response__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__ChangeCollisionSensitivity_Response__TYPE_NAME, 49, 49},
      {dsr_msgs2__srv__ChangeCollisionSensitivity_Response__FIELDS, 1, 1},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__ChangeCollisionSensitivity_Event__FIELD_NAME__info[] = "info";
static char dsr_msgs2__srv__ChangeCollisionSensitivity_Event__FIELD_NAME__request[] = "request";
static char dsr_msgs2__srv__ChangeCollisionSensitivity_Event__FIELD_NAME__response[] = "response";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__ChangeCollisionSensitivity_Event__FIELDS[] = {
  {
    {dsr_msgs2__srv__ChangeCollisionSensitivity_Event__FIELD_NAME__info, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__ChangeCollisionSensitivity_Event__FIELD_NAME__request, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__ChangeCollisionSensitivity_Request__TYPE_NAME, 48, 48},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__ChangeCollisionSensitivity_Event__FIELD_NAME__response, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__ChangeCollisionSensitivity_Response__TYPE_NAME, 49, 49},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__ChangeCollisionSensitivity_Event__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__ChangeCollisionSensitivity_Request__TYPE_NAME, 48, 48},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__ChangeCollisionSensitivity_Response__TYPE_NAME, 49, 49},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__ChangeCollisionSensitivity_Event__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__ChangeCollisionSensitivity_Event__TYPE_NAME, 46, 46},
      {dsr_msgs2__srv__ChangeCollisionSensitivity_Event__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__ChangeCollisionSensitivity_Event__REFERENCED_TYPE_DESCRIPTIONS, 4, 4},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__ChangeCollisionSensitivity_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__ChangeCollisionSensitivity_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[3].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "#____________________________________________________________________________________________\n"
  "# change_collision_sensitivity\n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "int8 sensitivity   # 0 ~ 100 \n"
  "---\n"
  "bool success";

static char srv_encoding[] = "srv";
static char implicit_encoding[] = "implicit";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__ChangeCollisionSensitivity__get_individual_type_description_source(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__ChangeCollisionSensitivity__TYPE_NAME, 40, 40},
    {srv_encoding, 3, 3},
    {toplevel_type_raw_source, 266, 266},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__ChangeCollisionSensitivity_Request__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__ChangeCollisionSensitivity_Request__TYPE_NAME, 48, 48},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__ChangeCollisionSensitivity_Response__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__ChangeCollisionSensitivity_Response__TYPE_NAME, 49, 49},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__ChangeCollisionSensitivity_Event__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__ChangeCollisionSensitivity_Event__TYPE_NAME, 46, 46},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__ChangeCollisionSensitivity__get_type_description_sources(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[6];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 6, 6};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__ChangeCollisionSensitivity__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__ChangeCollisionSensitivity_Event__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__ChangeCollisionSensitivity_Request__get_individual_type_description_source(NULL);
    sources[4] = *dsr_msgs2__srv__ChangeCollisionSensitivity_Response__get_individual_type_description_source(NULL);
    sources[5] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__ChangeCollisionSensitivity_Request__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__ChangeCollisionSensitivity_Request__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__ChangeCollisionSensitivity_Response__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__ChangeCollisionSensitivity_Response__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__ChangeCollisionSensitivity_Event__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[5];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 5, 5};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__ChangeCollisionSensitivity_Event__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__ChangeCollisionSensitivity_Request__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__ChangeCollisionSensitivity_Response__get_individual_type_description_source(NULL);
    sources[4] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
