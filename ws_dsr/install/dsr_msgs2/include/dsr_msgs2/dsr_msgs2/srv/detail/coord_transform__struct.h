// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from dsr_msgs2:srv/CoordTransform.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/coord_transform.h"


#ifndef DSR_MSGS2__SRV__DETAIL__COORD_TRANSFORM__STRUCT_H_
#define DSR_MSGS2__SRV__DETAIL__COORD_TRANSFORM__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

/// Struct defined in srv/CoordTransform in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__CoordTransform_Request
{
  /// task pos(posx)
  double pos_in[6];
  /// DR_BASE(0), DR_TOOL(1), DR_WORLD(2), user coord(101~200)
  /// <ref is only available in M2.40 or later>
  int8_t ref_in;
  /// DR_BASE(0), DR_TOOL(1), DR_WORLD(2), user coord(101~200)
  /// <ref is only available in M2.40 or later>
  int8_t ref_out;
} dsr_msgs2__srv__CoordTransform_Request;

// Struct for a sequence of dsr_msgs2__srv__CoordTransform_Request.
typedef struct dsr_msgs2__srv__CoordTransform_Request__Sequence
{
  dsr_msgs2__srv__CoordTransform_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__CoordTransform_Request__Sequence;

// Constants defined in the message

/// Struct defined in srv/CoordTransform in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__CoordTransform_Response
{
  /// task pos(posx)
  double conv_posx[6];
  bool success;
} dsr_msgs2__srv__CoordTransform_Response;

// Struct for a sequence of dsr_msgs2__srv__CoordTransform_Response.
typedef struct dsr_msgs2__srv__CoordTransform_Response__Sequence
{
  dsr_msgs2__srv__CoordTransform_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__CoordTransform_Response__Sequence;

// Constants defined in the message

// Include directives for member types
// Member 'info'
#include "service_msgs/msg/detail/service_event_info__struct.h"

// constants for array fields with an upper bound
// request
enum
{
  dsr_msgs2__srv__CoordTransform_Event__request__MAX_SIZE = 1
};
// response
enum
{
  dsr_msgs2__srv__CoordTransform_Event__response__MAX_SIZE = 1
};

/// Struct defined in srv/CoordTransform in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__CoordTransform_Event
{
  service_msgs__msg__ServiceEventInfo info;
  dsr_msgs2__srv__CoordTransform_Request__Sequence request;
  dsr_msgs2__srv__CoordTransform_Response__Sequence response;
} dsr_msgs2__srv__CoordTransform_Event;

// Struct for a sequence of dsr_msgs2__srv__CoordTransform_Event.
typedef struct dsr_msgs2__srv__CoordTransform_Event__Sequence
{
  dsr_msgs2__srv__CoordTransform_Event * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__CoordTransform_Event__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // DSR_MSGS2__SRV__DETAIL__COORD_TRANSFORM__STRUCT_H_
