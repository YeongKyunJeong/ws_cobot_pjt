// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from dsr_msgs2:srv/SetCtrlBoxAnalogOutputType.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/set_ctrl_box_analog_output_type.h"


#ifndef DSR_MSGS2__SRV__DETAIL__SET_CTRL_BOX_ANALOG_OUTPUT_TYPE__STRUCT_H_
#define DSR_MSGS2__SRV__DETAIL__SET_CTRL_BOX_ANALOG_OUTPUT_TYPE__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

/// Struct defined in srv/SetCtrlBoxAnalogOutputType in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Request
{
  /// 1 = ch1, 2= ch2
  int8_t channel;
  /// 0 = current, 1 = voltage
  int8_t mode;
} dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Request;

// Struct for a sequence of dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Request.
typedef struct dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Request__Sequence
{
  dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Request__Sequence;

// Constants defined in the message

/// Struct defined in srv/SetCtrlBoxAnalogOutputType in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Response
{
  bool success;
} dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Response;

// Struct for a sequence of dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Response.
typedef struct dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Response__Sequence
{
  dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Response__Sequence;

// Constants defined in the message

// Include directives for member types
// Member 'info'
#include "service_msgs/msg/detail/service_event_info__struct.h"

// constants for array fields with an upper bound
// request
enum
{
  dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Event__request__MAX_SIZE = 1
};
// response
enum
{
  dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Event__response__MAX_SIZE = 1
};

/// Struct defined in srv/SetCtrlBoxAnalogOutputType in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Event
{
  service_msgs__msg__ServiceEventInfo info;
  dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Request__Sequence request;
  dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Response__Sequence response;
} dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Event;

// Struct for a sequence of dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Event.
typedef struct dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Event__Sequence
{
  dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Event * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__SetCtrlBoxAnalogOutputType_Event__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // DSR_MSGS2__SRV__DETAIL__SET_CTRL_BOX_ANALOG_OUTPUT_TYPE__STRUCT_H_
