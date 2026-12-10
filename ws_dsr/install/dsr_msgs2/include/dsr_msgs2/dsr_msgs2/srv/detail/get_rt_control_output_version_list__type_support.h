// generated from rosidl_generator_c/resource/idl__type_support.h.em
// with input from dsr_msgs2:srv/GetRtControlOutputVersionList.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/get_rt_control_output_version_list.h"


#ifndef DSR_MSGS2__SRV__DETAIL__GET_RT_CONTROL_OUTPUT_VERSION_LIST__TYPE_SUPPORT_H_
#define DSR_MSGS2__SRV__DETAIL__GET_RT_CONTROL_OUTPUT_VERSION_LIST__TYPE_SUPPORT_H_

#include "rosidl_typesupport_interface/macros.h"

#include "dsr_msgs2/msg/rosidl_generator_c__visibility_control.h"

#ifdef __cplusplus
extern "C"
{
#endif

#include "rosidl_runtime_c/message_type_support_struct.h"

// Forward declare the get type support functions for this type.
ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(
  rosidl_typesupport_c,
  dsr_msgs2,
  srv,
  GetRtControlOutputVersionList_Request
)(void);

// already included above
// #include "rosidl_runtime_c/message_type_support_struct.h"

// Forward declare the get type support functions for this type.
ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(
  rosidl_typesupport_c,
  dsr_msgs2,
  srv,
  GetRtControlOutputVersionList_Response
)(void);

// already included above
// #include "rosidl_runtime_c/message_type_support_struct.h"

// Forward declare the get type support functions for this type.
ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(
  rosidl_typesupport_c,
  dsr_msgs2,
  srv,
  GetRtControlOutputVersionList_Event
)(void);

#include "rosidl_runtime_c/service_type_support_struct.h"

// Forward declare the get type support functions for this type.
ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
const rosidl_service_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__SERVICE_SYMBOL_NAME(
  rosidl_typesupport_c,
  dsr_msgs2,
  srv,
  GetRtControlOutputVersionList
)(void);

// Forward declare the function to create a service event message for this type.
ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
void *
ROSIDL_TYPESUPPORT_INTERFACE__SERVICE_CREATE_EVENT_MESSAGE_SYMBOL_NAME(
  rosidl_typesupport_c,
  dsr_msgs2,
  srv,
  GetRtControlOutputVersionList
)(
  const rosidl_service_introspection_info_t * info,
  rcutils_allocator_t * allocator,
  const void * request_message,
  const void * response_message);

// Forward declare the function to destroy a service event message for this type.
ROSIDL_GENERATOR_C_PUBLIC_dsr_msgs2
bool
ROSIDL_TYPESUPPORT_INTERFACE__SERVICE_DESTROY_EVENT_MESSAGE_SYMBOL_NAME(
  rosidl_typesupport_c,
  dsr_msgs2,
  srv,
  GetRtControlOutputVersionList
)(
  void * event_msg,
  rcutils_allocator_t * allocator);

#ifdef __cplusplus
}
#endif

#endif  // DSR_MSGS2__SRV__DETAIL__GET_RT_CONTROL_OUTPUT_VERSION_LIST__TYPE_SUPPORT_H_
