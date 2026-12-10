// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from onrobot_rg_msgs:srv/GripperPose.idl
// generated code does not contain a copyright notice

#include "onrobot_rg_msgs/srv/detail/gripper_pose__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_onrobot_rg_msgs
const rosidl_type_hash_t *
onrobot_rg_msgs__srv__GripperPose__get_type_hash(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x8e, 0x91, 0x27, 0x38, 0xa5, 0x17, 0x34, 0xe6,
      0x7b, 0x2a, 0xf4, 0x4c, 0xb7, 0x6d, 0xfd, 0xe6,
      0x64, 0xeb, 0x6c, 0x6a, 0x39, 0x24, 0x59, 0x2b,
      0x60, 0xfa, 0xbd, 0x64, 0x64, 0x0a, 0xd6, 0x35,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_onrobot_rg_msgs
const rosidl_type_hash_t *
onrobot_rg_msgs__srv__GripperPose_Request__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x9c, 0x81, 0x71, 0x61, 0xe0, 0x3b, 0x81, 0xf7,
      0x02, 0x55, 0x56, 0x12, 0x78, 0x20, 0xba, 0xbe,
      0x6e, 0x36, 0x1a, 0xae, 0xa6, 0xb3, 0xf9, 0x08,
      0xbf, 0xa1, 0xcf, 0x5f, 0xe3, 0x2a, 0x26, 0x55,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_onrobot_rg_msgs
const rosidl_type_hash_t *
onrobot_rg_msgs__srv__GripperPose_Response__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xa1, 0xdf, 0x2d, 0x14, 0x0f, 0xc5, 0xd7, 0x5e,
      0xd8, 0x3d, 0x5f, 0xae, 0x6c, 0xf7, 0xe6, 0xee,
      0x5c, 0xf6, 0xa3, 0x12, 0xa3, 0xbb, 0x43, 0x7d,
      0x55, 0x43, 0xdc, 0x38, 0xf6, 0x41, 0xc5, 0x8f,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_onrobot_rg_msgs
const rosidl_type_hash_t *
onrobot_rg_msgs__srv__GripperPose_Event__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x06, 0xbd, 0xad, 0x00, 0x0a, 0x37, 0x09, 0xe4,
      0xd7, 0x14, 0x05, 0xba, 0x6e, 0xe3, 0x2e, 0x04,
      0x43, 0x18, 0x07, 0x79, 0xf8, 0xf9, 0x90, 0xfd,
      0xab, 0xc2, 0xb2, 0xd4, 0xba, 0xd1, 0x5b, 0xc1,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types
#include "geometry_msgs/msg/detail/pose2_d__functions.h"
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
static const rosidl_type_hash_t geometry_msgs__msg__Pose2D__EXPECTED_HASH = {1, {
    0xd6, 0x8e, 0xfa, 0x5b, 0x46, 0xe7, 0x0f, 0x7b,
    0x16, 0xca, 0x23, 0x08, 0x54, 0x74, 0xfd, 0xac,
    0x5a, 0x44, 0xb6, 0x38, 0x78, 0x3e, 0xc4, 0x2f,
    0x66, 0x1d, 0xa6, 0x4d, 0xa4, 0x72, 0x4c, 0xcc,
  }};
static const rosidl_type_hash_t service_msgs__msg__ServiceEventInfo__EXPECTED_HASH = {1, {
    0x41, 0xbc, 0xbb, 0xe0, 0x7a, 0x75, 0xc9, 0xb5,
    0x2b, 0xc9, 0x6b, 0xfd, 0x5c, 0x24, 0xd7, 0xf0,
    0xfc, 0x0a, 0x08, 0xc0, 0xcb, 0x79, 0x21, 0xb3,
    0x37, 0x3c, 0x57, 0x32, 0x34, 0x5a, 0x6f, 0x45,
  }};
#endif

static char onrobot_rg_msgs__srv__GripperPose__TYPE_NAME[] = "onrobot_rg_msgs/srv/GripperPose";
static char builtin_interfaces__msg__Time__TYPE_NAME[] = "builtin_interfaces/msg/Time";
static char geometry_msgs__msg__Pose2D__TYPE_NAME[] = "geometry_msgs/msg/Pose2D";
static char onrobot_rg_msgs__srv__GripperPose_Event__TYPE_NAME[] = "onrobot_rg_msgs/srv/GripperPose_Event";
static char onrobot_rg_msgs__srv__GripperPose_Request__TYPE_NAME[] = "onrobot_rg_msgs/srv/GripperPose_Request";
static char onrobot_rg_msgs__srv__GripperPose_Response__TYPE_NAME[] = "onrobot_rg_msgs/srv/GripperPose_Response";
static char service_msgs__msg__ServiceEventInfo__TYPE_NAME[] = "service_msgs/msg/ServiceEventInfo";

// Define type names, field names, and default values
static char onrobot_rg_msgs__srv__GripperPose__FIELD_NAME__request_message[] = "request_message";
static char onrobot_rg_msgs__srv__GripperPose__FIELD_NAME__response_message[] = "response_message";
static char onrobot_rg_msgs__srv__GripperPose__FIELD_NAME__event_message[] = "event_message";

static rosidl_runtime_c__type_description__Field onrobot_rg_msgs__srv__GripperPose__FIELDS[] = {
  {
    {onrobot_rg_msgs__srv__GripperPose__FIELD_NAME__request_message, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {onrobot_rg_msgs__srv__GripperPose_Request__TYPE_NAME, 39, 39},
    },
    {NULL, 0, 0},
  },
  {
    {onrobot_rg_msgs__srv__GripperPose__FIELD_NAME__response_message, 16, 16},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {onrobot_rg_msgs__srv__GripperPose_Response__TYPE_NAME, 40, 40},
    },
    {NULL, 0, 0},
  },
  {
    {onrobot_rg_msgs__srv__GripperPose__FIELD_NAME__event_message, 13, 13},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {onrobot_rg_msgs__srv__GripperPose_Event__TYPE_NAME, 37, 37},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription onrobot_rg_msgs__srv__GripperPose__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {geometry_msgs__msg__Pose2D__TYPE_NAME, 24, 24},
    {NULL, 0, 0},
  },
  {
    {onrobot_rg_msgs__srv__GripperPose_Event__TYPE_NAME, 37, 37},
    {NULL, 0, 0},
  },
  {
    {onrobot_rg_msgs__srv__GripperPose_Request__TYPE_NAME, 39, 39},
    {NULL, 0, 0},
  },
  {
    {onrobot_rg_msgs__srv__GripperPose_Response__TYPE_NAME, 40, 40},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
onrobot_rg_msgs__srv__GripperPose__get_type_description(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {onrobot_rg_msgs__srv__GripperPose__TYPE_NAME, 31, 31},
      {onrobot_rg_msgs__srv__GripperPose__FIELDS, 3, 3},
    },
    {onrobot_rg_msgs__srv__GripperPose__REFERENCED_TYPE_DESCRIPTIONS, 6, 6},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&geometry_msgs__msg__Pose2D__EXPECTED_HASH, geometry_msgs__msg__Pose2D__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[1].fields = geometry_msgs__msg__Pose2D__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = onrobot_rg_msgs__srv__GripperPose_Event__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[3].fields = onrobot_rg_msgs__srv__GripperPose_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[4].fields = onrobot_rg_msgs__srv__GripperPose_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[5].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char onrobot_rg_msgs__srv__GripperPose_Request__FIELD_NAME__known[] = "known";

static rosidl_runtime_c__type_description__Field onrobot_rg_msgs__srv__GripperPose_Request__FIELDS[] = {
  {
    {onrobot_rg_msgs__srv__GripperPose_Request__FIELD_NAME__known, 5, 5},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {geometry_msgs__msg__Pose2D__TYPE_NAME, 24, 24},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription onrobot_rg_msgs__srv__GripperPose_Request__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {geometry_msgs__msg__Pose2D__TYPE_NAME, 24, 24},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
onrobot_rg_msgs__srv__GripperPose_Request__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {onrobot_rg_msgs__srv__GripperPose_Request__TYPE_NAME, 39, 39},
      {onrobot_rg_msgs__srv__GripperPose_Request__FIELDS, 1, 1},
    },
    {onrobot_rg_msgs__srv__GripperPose_Request__REFERENCED_TYPE_DESCRIPTIONS, 1, 1},
  };
  if (!constructed) {
    assert(0 == memcmp(&geometry_msgs__msg__Pose2D__EXPECTED_HASH, geometry_msgs__msg__Pose2D__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = geometry_msgs__msg__Pose2D__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char onrobot_rg_msgs__srv__GripperPose_Response__FIELD_NAME__pose[] = "pose";

static rosidl_runtime_c__type_description__Field onrobot_rg_msgs__srv__GripperPose_Response__FIELDS[] = {
  {
    {onrobot_rg_msgs__srv__GripperPose_Response__FIELD_NAME__pose, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {geometry_msgs__msg__Pose2D__TYPE_NAME, 24, 24},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription onrobot_rg_msgs__srv__GripperPose_Response__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {geometry_msgs__msg__Pose2D__TYPE_NAME, 24, 24},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
onrobot_rg_msgs__srv__GripperPose_Response__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {onrobot_rg_msgs__srv__GripperPose_Response__TYPE_NAME, 40, 40},
      {onrobot_rg_msgs__srv__GripperPose_Response__FIELDS, 1, 1},
    },
    {onrobot_rg_msgs__srv__GripperPose_Response__REFERENCED_TYPE_DESCRIPTIONS, 1, 1},
  };
  if (!constructed) {
    assert(0 == memcmp(&geometry_msgs__msg__Pose2D__EXPECTED_HASH, geometry_msgs__msg__Pose2D__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = geometry_msgs__msg__Pose2D__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char onrobot_rg_msgs__srv__GripperPose_Event__FIELD_NAME__info[] = "info";
static char onrobot_rg_msgs__srv__GripperPose_Event__FIELD_NAME__request[] = "request";
static char onrobot_rg_msgs__srv__GripperPose_Event__FIELD_NAME__response[] = "response";

static rosidl_runtime_c__type_description__Field onrobot_rg_msgs__srv__GripperPose_Event__FIELDS[] = {
  {
    {onrobot_rg_msgs__srv__GripperPose_Event__FIELD_NAME__info, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    },
    {NULL, 0, 0},
  },
  {
    {onrobot_rg_msgs__srv__GripperPose_Event__FIELD_NAME__request, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {onrobot_rg_msgs__srv__GripperPose_Request__TYPE_NAME, 39, 39},
    },
    {NULL, 0, 0},
  },
  {
    {onrobot_rg_msgs__srv__GripperPose_Event__FIELD_NAME__response, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {onrobot_rg_msgs__srv__GripperPose_Response__TYPE_NAME, 40, 40},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription onrobot_rg_msgs__srv__GripperPose_Event__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {geometry_msgs__msg__Pose2D__TYPE_NAME, 24, 24},
    {NULL, 0, 0},
  },
  {
    {onrobot_rg_msgs__srv__GripperPose_Request__TYPE_NAME, 39, 39},
    {NULL, 0, 0},
  },
  {
    {onrobot_rg_msgs__srv__GripperPose_Response__TYPE_NAME, 40, 40},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
onrobot_rg_msgs__srv__GripperPose_Event__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {onrobot_rg_msgs__srv__GripperPose_Event__TYPE_NAME, 37, 37},
      {onrobot_rg_msgs__srv__GripperPose_Event__FIELDS, 3, 3},
    },
    {onrobot_rg_msgs__srv__GripperPose_Event__REFERENCED_TYPE_DESCRIPTIONS, 5, 5},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&geometry_msgs__msg__Pose2D__EXPECTED_HASH, geometry_msgs__msg__Pose2D__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[1].fields = geometry_msgs__msg__Pose2D__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = onrobot_rg_msgs__srv__GripperPose_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[3].fields = onrobot_rg_msgs__srv__GripperPose_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[4].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "geometry_msgs/Pose2D known\n"
  "---\n"
  "geometry_msgs/Pose2D pose";

static char srv_encoding[] = "srv";
static char implicit_encoding[] = "implicit";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
onrobot_rg_msgs__srv__GripperPose__get_individual_type_description_source(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {onrobot_rg_msgs__srv__GripperPose__TYPE_NAME, 31, 31},
    {srv_encoding, 3, 3},
    {toplevel_type_raw_source, 56, 56},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
onrobot_rg_msgs__srv__GripperPose_Request__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {onrobot_rg_msgs__srv__GripperPose_Request__TYPE_NAME, 39, 39},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
onrobot_rg_msgs__srv__GripperPose_Response__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {onrobot_rg_msgs__srv__GripperPose_Response__TYPE_NAME, 40, 40},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
onrobot_rg_msgs__srv__GripperPose_Event__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {onrobot_rg_msgs__srv__GripperPose_Event__TYPE_NAME, 37, 37},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
onrobot_rg_msgs__srv__GripperPose__get_type_description_sources(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[7];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 7, 7};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *onrobot_rg_msgs__srv__GripperPose__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *geometry_msgs__msg__Pose2D__get_individual_type_description_source(NULL);
    sources[3] = *onrobot_rg_msgs__srv__GripperPose_Event__get_individual_type_description_source(NULL);
    sources[4] = *onrobot_rg_msgs__srv__GripperPose_Request__get_individual_type_description_source(NULL);
    sources[5] = *onrobot_rg_msgs__srv__GripperPose_Response__get_individual_type_description_source(NULL);
    sources[6] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
onrobot_rg_msgs__srv__GripperPose_Request__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[2];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 2, 2};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *onrobot_rg_msgs__srv__GripperPose_Request__get_individual_type_description_source(NULL),
    sources[1] = *geometry_msgs__msg__Pose2D__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
onrobot_rg_msgs__srv__GripperPose_Response__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[2];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 2, 2};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *onrobot_rg_msgs__srv__GripperPose_Response__get_individual_type_description_source(NULL),
    sources[1] = *geometry_msgs__msg__Pose2D__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
onrobot_rg_msgs__srv__GripperPose_Event__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[6];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 6, 6};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *onrobot_rg_msgs__srv__GripperPose_Event__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *geometry_msgs__msg__Pose2D__get_individual_type_description_source(NULL);
    sources[3] = *onrobot_rg_msgs__srv__GripperPose_Request__get_individual_type_description_source(NULL);
    sources[4] = *onrobot_rg_msgs__srv__GripperPose_Response__get_individual_type_description_source(NULL);
    sources[5] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
