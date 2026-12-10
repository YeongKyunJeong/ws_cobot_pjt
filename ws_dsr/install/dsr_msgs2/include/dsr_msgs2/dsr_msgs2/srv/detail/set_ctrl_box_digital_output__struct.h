// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from dsr_msgs2:srv/SetCtrlBoxDigitalOutput.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/set_ctrl_box_digital_output.h"


#ifndef DSR_MSGS2__SRV__DETAIL__SET_CTRL_BOX_DIGITAL_OUTPUT__STRUCT_H_
#define DSR_MSGS2__SRV__DETAIL__SET_CTRL_BOX_DIGITAL_OUTPUT__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

/// Struct defined in srv/SetCtrlBoxDigitalOutput in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Request
{
  /// ctrlbox digital output port(1 ~ 16)
  int8_t index;
  /// 0 : ON, 1 : OFF
  int8_t value;
} dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Request;

// Struct for a sequence of dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Request.
typedef struct dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Request__Sequence
{
  dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Request__Sequence;

// Constants defined in the message

/// Struct defined in srv/SetCtrlBoxDigitalOutput in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Response
{
  bool success;
} dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Response;

// Struct for a sequence of dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Response.
typedef struct dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Response__Sequence
{
  dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Response__Sequence;

// Constants defined in the message

// Include directives for member types
// Member 'info'
#include "service_msgs/msg/detail/service_event_info__struct.h"

// constants for array fields with an upper bound
// request
enum
{
  dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Event__request__MAX_SIZE = 1
};
// response
enum
{
  dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Event__response__MAX_SIZE = 1
};

/// Struct defined in srv/SetCtrlBoxDigitalOutput in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Event
{
  service_msgs__msg__ServiceEventInfo info;
  dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Request__Sequence request;
  dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Response__Sequence response;
} dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Event;

// Struct for a sequence of dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Event.
typedef struct dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Event__Sequence
{
  dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Event * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__SetCtrlBoxDigitalOutput_Event__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // DSR_MSGS2__SRV__DETAIL__SET_CTRL_BOX_DIGITAL_OUTPUT__STRUCT_H_
