// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from onrobot_rg_msgs:srv/GripperPose.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "onrobot_rg_msgs/srv/gripper_pose.h"


#ifndef ONROBOT_RG_MSGS__SRV__DETAIL__GRIPPER_POSE__STRUCT_H_
#define ONROBOT_RG_MSGS__SRV__DETAIL__GRIPPER_POSE__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'known'
#include "geometry_msgs/msg/detail/pose2_d__struct.h"

/// Struct defined in srv/GripperPose in the package onrobot_rg_msgs.
typedef struct onrobot_rg_msgs__srv__GripperPose_Request
{
  geometry_msgs__msg__Pose2D known;
} onrobot_rg_msgs__srv__GripperPose_Request;

// Struct for a sequence of onrobot_rg_msgs__srv__GripperPose_Request.
typedef struct onrobot_rg_msgs__srv__GripperPose_Request__Sequence
{
  onrobot_rg_msgs__srv__GripperPose_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} onrobot_rg_msgs__srv__GripperPose_Request__Sequence;

// Constants defined in the message

// Include directives for member types
// Member 'pose'
// already included above
// #include "geometry_msgs/msg/detail/pose2_d__struct.h"

/// Struct defined in srv/GripperPose in the package onrobot_rg_msgs.
typedef struct onrobot_rg_msgs__srv__GripperPose_Response
{
  geometry_msgs__msg__Pose2D pose;
} onrobot_rg_msgs__srv__GripperPose_Response;

// Struct for a sequence of onrobot_rg_msgs__srv__GripperPose_Response.
typedef struct onrobot_rg_msgs__srv__GripperPose_Response__Sequence
{
  onrobot_rg_msgs__srv__GripperPose_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} onrobot_rg_msgs__srv__GripperPose_Response__Sequence;

// Constants defined in the message

// Include directives for member types
// Member 'info'
#include "service_msgs/msg/detail/service_event_info__struct.h"

// constants for array fields with an upper bound
// request
enum
{
  onrobot_rg_msgs__srv__GripperPose_Event__request__MAX_SIZE = 1
};
// response
enum
{
  onrobot_rg_msgs__srv__GripperPose_Event__response__MAX_SIZE = 1
};

/// Struct defined in srv/GripperPose in the package onrobot_rg_msgs.
typedef struct onrobot_rg_msgs__srv__GripperPose_Event
{
  service_msgs__msg__ServiceEventInfo info;
  onrobot_rg_msgs__srv__GripperPose_Request__Sequence request;
  onrobot_rg_msgs__srv__GripperPose_Response__Sequence response;
} onrobot_rg_msgs__srv__GripperPose_Event;

// Struct for a sequence of onrobot_rg_msgs__srv__GripperPose_Event.
typedef struct onrobot_rg_msgs__srv__GripperPose_Event__Sequence
{
  onrobot_rg_msgs__srv__GripperPose_Event * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} onrobot_rg_msgs__srv__GripperPose_Event__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // ONROBOT_RG_MSGS__SRV__DETAIL__GRIPPER_POSE__STRUCT_H_
