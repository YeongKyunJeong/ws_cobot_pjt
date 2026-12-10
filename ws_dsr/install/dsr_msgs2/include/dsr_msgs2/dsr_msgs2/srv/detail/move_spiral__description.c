// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dsr_msgs2:srv/MoveSpiral.idl
// generated code does not contain a copyright notice

#include "dsr_msgs2/srv/detail/move_spiral__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__MoveSpiral__get_type_hash(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x4b, 0x99, 0x11, 0x91, 0x63, 0x41, 0x6e, 0xbb,
      0x34, 0x75, 0x7c, 0x6a, 0x32, 0x5d, 0x61, 0x6d,
      0xb3, 0x53, 0xa3, 0x71, 0xad, 0xc1, 0xf0, 0x41,
      0xb0, 0x77, 0x14, 0x91, 0xc8, 0x06, 0x7c, 0x81,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__MoveSpiral_Request__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x79, 0x97, 0x85, 0x83, 0x67, 0xaf, 0xe7, 0xbb,
      0x88, 0x5a, 0x65, 0x04, 0xb3, 0xac, 0x5b, 0x49,
      0xac, 0x68, 0x00, 0x59, 0x7e, 0xa4, 0x2a, 0x30,
      0x00, 0x04, 0x4b, 0xee, 0x42, 0xe8, 0xe9, 0x9a,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__MoveSpiral_Response__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x7a, 0x58, 0xb0, 0x16, 0x7e, 0x98, 0x76, 0x24,
      0x50, 0xd9, 0x91, 0x48, 0x32, 0x7e, 0xf1, 0xa7,
      0x4e, 0xb1, 0x3d, 0xfc, 0x11, 0xef, 0x0c, 0xdc,
      0x67, 0x7c, 0x3a, 0xbd, 0xcc, 0x4b, 0x93, 0x03,
    }};
  return &hash;
}

ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_type_hash_t *
dsr_msgs2__srv__MoveSpiral_Event__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x01, 0x62, 0xb8, 0x46, 0xbd, 0x3f, 0xce, 0xf2,
      0xed, 0x13, 0x74, 0x89, 0x4d, 0x29, 0xa2, 0x73,
      0x6b, 0xd9, 0xdd, 0xe6, 0x10, 0x37, 0x96, 0x51,
      0x88, 0xe0, 0xd7, 0xa4, 0xb3, 0x44, 0x28, 0x20,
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

static char dsr_msgs2__srv__MoveSpiral__TYPE_NAME[] = "dsr_msgs2/srv/MoveSpiral";
static char builtin_interfaces__msg__Time__TYPE_NAME[] = "builtin_interfaces/msg/Time";
static char dsr_msgs2__srv__MoveSpiral_Event__TYPE_NAME[] = "dsr_msgs2/srv/MoveSpiral_Event";
static char dsr_msgs2__srv__MoveSpiral_Request__TYPE_NAME[] = "dsr_msgs2/srv/MoveSpiral_Request";
static char dsr_msgs2__srv__MoveSpiral_Response__TYPE_NAME[] = "dsr_msgs2/srv/MoveSpiral_Response";
static char service_msgs__msg__ServiceEventInfo__TYPE_NAME[] = "service_msgs/msg/ServiceEventInfo";

// Define type names, field names, and default values
static char dsr_msgs2__srv__MoveSpiral__FIELD_NAME__request_message[] = "request_message";
static char dsr_msgs2__srv__MoveSpiral__FIELD_NAME__response_message[] = "response_message";
static char dsr_msgs2__srv__MoveSpiral__FIELD_NAME__event_message[] = "event_message";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__MoveSpiral__FIELDS[] = {
  {
    {dsr_msgs2__srv__MoveSpiral__FIELD_NAME__request_message, 15, 15},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__MoveSpiral_Request__TYPE_NAME, 32, 32},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral__FIELD_NAME__response_message, 16, 16},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__MoveSpiral_Response__TYPE_NAME, 33, 33},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral__FIELD_NAME__event_message, 13, 13},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dsr_msgs2__srv__MoveSpiral_Event__TYPE_NAME, 30, 30},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__MoveSpiral__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Event__TYPE_NAME, 30, 30},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Request__TYPE_NAME, 32, 32},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Response__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__MoveSpiral__get_type_description(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__MoveSpiral__TYPE_NAME, 24, 24},
      {dsr_msgs2__srv__MoveSpiral__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__MoveSpiral__REFERENCED_TYPE_DESCRIPTIONS, 5, 5},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__MoveSpiral_Event__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__MoveSpiral_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[3].fields = dsr_msgs2__srv__MoveSpiral_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[4].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__revolution[] = "revolution";
static char dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__max_radius[] = "max_radius";
static char dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__max_length[] = "max_length";
static char dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__target_pos[] = "target_pos";
static char dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__vel[] = "vel";
static char dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__acc[] = "acc";
static char dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__time[] = "time";
static char dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__task_axis[] = "task_axis";
static char dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__ref[] = "ref";
static char dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__mode[] = "mode";
static char dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__spiral_dir[] = "spiral_dir";
static char dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__rot_dir[] = "rot_dir";
static char dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__sync_type[] = "sync_type";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__MoveSpiral_Request__FIELDS[] = {
  {
    {dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__revolution, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__max_radius, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__max_length, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__target_pos, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      3,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__vel, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__acc, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE_ARRAY,
      2,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__time, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_DOUBLE,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__task_axis, 9, 9},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__ref, 3, 3},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__mode, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__spiral_dir, 10, 10},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__rot_dir, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_INT8,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Request__FIELD_NAME__sync_type, 9, 9},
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
dsr_msgs2__srv__MoveSpiral_Request__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__MoveSpiral_Request__TYPE_NAME, 32, 32},
      {dsr_msgs2__srv__MoveSpiral_Request__FIELDS, 13, 13},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__MoveSpiral_Response__FIELD_NAME__success[] = "success";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__MoveSpiral_Response__FIELDS[] = {
  {
    {dsr_msgs2__srv__MoveSpiral_Response__FIELD_NAME__success, 7, 7},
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
dsr_msgs2__srv__MoveSpiral_Response__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__MoveSpiral_Response__TYPE_NAME, 33, 33},
      {dsr_msgs2__srv__MoveSpiral_Response__FIELDS, 1, 1},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}
// Define type names, field names, and default values
static char dsr_msgs2__srv__MoveSpiral_Event__FIELD_NAME__info[] = "info";
static char dsr_msgs2__srv__MoveSpiral_Event__FIELD_NAME__request[] = "request";
static char dsr_msgs2__srv__MoveSpiral_Event__FIELD_NAME__response[] = "response";

static rosidl_runtime_c__type_description__Field dsr_msgs2__srv__MoveSpiral_Event__FIELDS[] = {
  {
    {dsr_msgs2__srv__MoveSpiral_Event__FIELD_NAME__info, 4, 4},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Event__FIELD_NAME__request, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__MoveSpiral_Request__TYPE_NAME, 32, 32},
    },
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Event__FIELD_NAME__response, 8, 8},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE_BOUNDED_SEQUENCE,
      1,
      0,
      {dsr_msgs2__srv__MoveSpiral_Response__TYPE_NAME, 33, 33},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dsr_msgs2__srv__MoveSpiral_Event__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Request__TYPE_NAME, 32, 32},
    {NULL, 0, 0},
  },
  {
    {dsr_msgs2__srv__MoveSpiral_Response__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
  {
    {service_msgs__msg__ServiceEventInfo__TYPE_NAME, 33, 33},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dsr_msgs2__srv__MoveSpiral_Event__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dsr_msgs2__srv__MoveSpiral_Event__TYPE_NAME, 30, 30},
      {dsr_msgs2__srv__MoveSpiral_Event__FIELDS, 3, 3},
    },
    {dsr_msgs2__srv__MoveSpiral_Event__REFERENCED_TYPE_DESCRIPTIONS, 4, 4},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[1].fields = dsr_msgs2__srv__MoveSpiral_Request__get_type_description(NULL)->type_description.fields;
    description.referenced_type_descriptions.data[2].fields = dsr_msgs2__srv__MoveSpiral_Response__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&service_msgs__msg__ServiceEventInfo__EXPECTED_HASH, service_msgs__msg__ServiceEventInfo__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[3].fields = service_msgs__msg__ServiceEventInfo__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "#____________________________________________________________________________________________\n"
  "# move_spiral  \n"
  "#____________________________________________________________________________________________\n"
  "\n"
  "float64    revolution       # Total number of revolutions \n"
  "float64    max_radius       # Final spiral radius [mm]\n"
  "float64    max_length       # Distance moved in the axis direction [mm]\n"
  "float64[3] target_pos       # Target position [mm]. If used, max_radius and max_length are ignored\n"
  "float64[2] vel              # set velocity: [mm/sec], [deg/sec]\n"
  "float64[2] acc              # set acceleration: [mm/sec2], [deg/sec2]\n"
  "float64    time #= 0.0      # Total execution time <sec> \n"
  "int8       task_axis        # TASK_AXIS_X = 0, TASK_AXIS_Y = 1, TASK_AXIS_Z = 2   \n"
  "int8       ref  #= 1        # DR_BASE(0), DR_TOOL(1), DR_WORLD(2)\n"
  "                            # <DR_WORLD is only available in M2.40 or later \n"
  "int8       mode #= 0        # MOVE_MODE_ABSOLUTE=0, MOVE_MODE_RELATIVE=1 \n"
  "int8       spiral_dir #= 0  # MOVE_SPIRAL_OUTWARD=0, MOVE_SPIRAL_INWARD=1\n"
  "int8       rot_dir #=0      # MOVE_SPIRAL_FORWARD=0, MOVE_SPIRAL_REVERSE=1 \n"
  "int8       sync_type #=0    # SYNC = 0, ASYNC = 1 \n"
  "---\n"
  "bool success";

static char srv_encoding[] = "srv";
static char implicit_encoding[] = "implicit";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__MoveSpiral__get_individual_type_description_source(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__MoveSpiral__TYPE_NAME, 24, 24},
    {srv_encoding, 3, 3},
    {toplevel_type_raw_source, 1200, 1200},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__MoveSpiral_Request__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__MoveSpiral_Request__TYPE_NAME, 32, 32},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__MoveSpiral_Response__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__MoveSpiral_Response__TYPE_NAME, 33, 33},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource *
dsr_msgs2__srv__MoveSpiral_Event__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dsr_msgs2__srv__MoveSpiral_Event__TYPE_NAME, 30, 30},
    {implicit_encoding, 8, 8},
    {NULL, 0, 0},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__MoveSpiral__get_type_description_sources(
  const rosidl_service_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[6];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 6, 6};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__MoveSpiral__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__MoveSpiral_Event__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__MoveSpiral_Request__get_individual_type_description_source(NULL);
    sources[4] = *dsr_msgs2__srv__MoveSpiral_Response__get_individual_type_description_source(NULL);
    sources[5] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__MoveSpiral_Request__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__MoveSpiral_Request__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__MoveSpiral_Response__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__MoveSpiral_Response__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dsr_msgs2__srv__MoveSpiral_Event__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[5];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 5, 5};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dsr_msgs2__srv__MoveSpiral_Event__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dsr_msgs2__srv__MoveSpiral_Request__get_individual_type_description_source(NULL);
    sources[3] = *dsr_msgs2__srv__MoveSpiral_Response__get_individual_type_description_source(NULL);
    sources[4] = *service_msgs__msg__ServiceEventInfo__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
