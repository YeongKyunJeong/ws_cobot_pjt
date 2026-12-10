// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from dsr_msgs2:srv/GetDesiredVelj.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/get_desired_velj.h"


#ifndef DSR_MSGS2__SRV__DETAIL__GET_DESIRED_VELJ__STRUCT_H_
#define DSR_MSGS2__SRV__DETAIL__GET_DESIRED_VELJ__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

/// Struct defined in srv/GetDesiredVelj in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__GetDesiredVelj_Request
{
  uint8_t structure_needs_at_least_one_member;
} dsr_msgs2__srv__GetDesiredVelj_Request;

// Struct for a sequence of dsr_msgs2__srv__GetDesiredVelj_Request.
typedef struct dsr_msgs2__srv__GetDesiredVelj_Request__Sequence
{
  dsr_msgs2__srv__GetDesiredVelj_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__GetDesiredVelj_Request__Sequence;

// Constants defined in the message

/// Struct defined in srv/GetDesiredVelj in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__GetDesiredVelj_Response
{
  /// Target joint velocity
  double joint_vel[6];
  bool success;
} dsr_msgs2__srv__GetDesiredVelj_Response;

// Struct for a sequence of dsr_msgs2__srv__GetDesiredVelj_Response.
typedef struct dsr_msgs2__srv__GetDesiredVelj_Response__Sequence
{
  dsr_msgs2__srv__GetDesiredVelj_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__GetDesiredVelj_Response__Sequence;

// Constants defined in the message

// Include directives for member types
// Member 'info'
#include "service_msgs/msg/detail/service_event_info__struct.h"

// constants for array fields with an upper bound
// request
enum
{
  dsr_msgs2__srv__GetDesiredVelj_Event__request__MAX_SIZE = 1
};
// response
enum
{
  dsr_msgs2__srv__GetDesiredVelj_Event__response__MAX_SIZE = 1
};

/// Struct defined in srv/GetDesiredVelj in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__GetDesiredVelj_Event
{
  service_msgs__msg__ServiceEventInfo info;
  dsr_msgs2__srv__GetDesiredVelj_Request__Sequence request;
  dsr_msgs2__srv__GetDesiredVelj_Response__Sequence response;
} dsr_msgs2__srv__GetDesiredVelj_Event;

// Struct for a sequence of dsr_msgs2__srv__GetDesiredVelj_Event.
typedef struct dsr_msgs2__srv__GetDesiredVelj_Event__Sequence
{
  dsr_msgs2__srv__GetDesiredVelj_Event * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__GetDesiredVelj_Event__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // DSR_MSGS2__SRV__DETAIL__GET_DESIRED_VELJ__STRUCT_H_
