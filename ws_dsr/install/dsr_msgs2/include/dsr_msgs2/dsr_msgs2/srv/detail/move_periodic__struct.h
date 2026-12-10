// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from dsr_msgs2:srv/MovePeriodic.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/move_periodic.h"


#ifndef DSR_MSGS2__SRV__DETAIL__MOVE_PERIODIC__STRUCT_H_
#define DSR_MSGS2__SRV__DETAIL__MOVE_PERIODIC__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

/// Struct defined in srv/MovePeriodic in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__MovePeriodic_Request
{
  /// Amplitude (motion between -amp and +amp) [mm] or [deg]
  double amp[6];
  /// Period (time for 1 cycle)
  double periodic[6];
  /// Acc-, dec- time
  double acc;
  /// Repetition count
  int8_t repeat;
  /// = 1        # DR_BASE(0), DR_TOOL(1), DR_WORLD(2)
  ///  <DR_WORLD is only available in M2.40 or later
  int8_t ref;
  /// =0     # SYNC = 0, ASYNC = 1
  int8_t sync_type;
} dsr_msgs2__srv__MovePeriodic_Request;

// Struct for a sequence of dsr_msgs2__srv__MovePeriodic_Request.
typedef struct dsr_msgs2__srv__MovePeriodic_Request__Sequence
{
  dsr_msgs2__srv__MovePeriodic_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__MovePeriodic_Request__Sequence;

// Constants defined in the message

/// Struct defined in srv/MovePeriodic in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__MovePeriodic_Response
{
  bool success;
} dsr_msgs2__srv__MovePeriodic_Response;

// Struct for a sequence of dsr_msgs2__srv__MovePeriodic_Response.
typedef struct dsr_msgs2__srv__MovePeriodic_Response__Sequence
{
  dsr_msgs2__srv__MovePeriodic_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__MovePeriodic_Response__Sequence;

// Constants defined in the message

// Include directives for member types
// Member 'info'
#include "service_msgs/msg/detail/service_event_info__struct.h"

// constants for array fields with an upper bound
// request
enum
{
  dsr_msgs2__srv__MovePeriodic_Event__request__MAX_SIZE = 1
};
// response
enum
{
  dsr_msgs2__srv__MovePeriodic_Event__response__MAX_SIZE = 1
};

/// Struct defined in srv/MovePeriodic in the package dsr_msgs2.
typedef struct dsr_msgs2__srv__MovePeriodic_Event
{
  service_msgs__msg__ServiceEventInfo info;
  dsr_msgs2__srv__MovePeriodic_Request__Sequence request;
  dsr_msgs2__srv__MovePeriodic_Response__Sequence response;
} dsr_msgs2__srv__MovePeriodic_Event;

// Struct for a sequence of dsr_msgs2__srv__MovePeriodic_Event.
typedef struct dsr_msgs2__srv__MovePeriodic_Event__Sequence
{
  dsr_msgs2__srv__MovePeriodic_Event * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} dsr_msgs2__srv__MovePeriodic_Event__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // DSR_MSGS2__SRV__DETAIL__MOVE_PERIODIC__STRUCT_H_
