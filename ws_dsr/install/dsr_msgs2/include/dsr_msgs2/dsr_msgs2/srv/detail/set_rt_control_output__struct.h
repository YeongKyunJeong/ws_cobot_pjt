// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from dsr_msgs2:srv/SetRtControlOutput.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/set_rt_control_output.h"


#ifndef DSR_MSGS2__SRV__DETAIL__SET_RT_CONTROL_OUTPUT__STRUCT_H_
#define DSR_MSGS2__SRV__DETAIL__SET_RT_CONTROL_OUTPUT__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'version'
#include "rosidl_runtime_c/string.h"

/// Struct defined in srv/SetRtControlOutput in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__SetRtControlOutput_Request
{
  rosidl_runtime_c__String version;
  double period;
  int32_t loss;
} dsr_msgs2__srv__SetRtControlOutput_Request;

// Struct for a sequence of dsr_msgs2__srv__SetRtControlOutput_Request.
typedef struct dsr_msgs2__srv__SetRtControlOutput_Request__Sequence
{
  dsr_msgs2__srv__SetRtControlOutput_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__SetRtControlOutput_Request__Sequence;

// Constants defined in the message

/// Struct defined in srv/SetRtControlOutput in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__SetRtControlOutput_Response
{
  bool success;
} dsr_msgs2__srv__SetRtControlOutput_Response;

// Struct for a sequence of dsr_msgs2__srv__SetRtControlOutput_Response.
typedef struct dsr_msgs2__srv__SetRtControlOutput_Response__Sequence
{
  dsr_msgs2__srv__SetRtControlOutput_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__SetRtControlOutput_Response__Sequence;

// Constants defined in the message

// Include directives for member types
// Member 'info'
#include "service_msgs/msg/detail/service_event_info__struct.h"

// constants for array fields with an upper bound
// request
enum
{
  dsr_msgs2__srv__SetRtControlOutput_Event__request__MAX_SIZE = 1
};
// response
enum
{
  dsr_msgs2__srv__SetRtControlOutput_Event__response__MAX_SIZE = 1
};

/// Struct defined in srv/SetRtControlOutput in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__SetRtControlOutput_Event
{
  service_msgs__msg__ServiceEventInfo info;
  dsr_msgs2__srv__SetRtControlOutput_Request__Sequence request;
  dsr_msgs2__srv__SetRtControlOutput_Response__Sequence response;
} dsr_msgs2__srv__SetRtControlOutput_Event;

// Struct for a sequence of dsr_msgs2__srv__SetRtControlOutput_Event.
typedef struct dsr_msgs2__srv__SetRtControlOutput_Event__Sequence
{
  dsr_msgs2__srv__SetRtControlOutput_Event * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__SetRtControlOutput_Event__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // DSR_MSGS2__SRV__DETAIL__SET_RT_CONTROL_OUTPUT__STRUCT_H_
