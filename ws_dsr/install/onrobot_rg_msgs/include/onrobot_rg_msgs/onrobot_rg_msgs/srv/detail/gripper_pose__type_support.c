// generated from rosidl_generator_c/resource/idl__type_support.c.em
// with input from onrobot_rg_msgs:srv/GripperPose.idl
// generated code does not contain a copyright notice

#include <string.h>

#include "onrobot_rg_msgs/srv/detail/gripper_pose__type_support.h"
#include "onrobot_rg_msgs/srv/detail/gripper_pose__functions.h"
#include "onrobot_rg_msgs/srv/detail/gripper_pose__struct.h"
#include "rosidl_typesupport_interface/macros.h"

#ifdef __cplusplus
extern "C"
{
#endif


void *
ROSIDL_TYPESUPPORT_INTERFACE__SERVICE_CREATE_EVENT_MESSAGE_SYMBOL_NAME(
  rosidl_typesupport_c,
  onrobot_rg_msgs,
  srv,
  GripperPose
)(
  const rosidl_service_introspection_info_t * info,
  rcutils_allocator_t * allocator,
  const void * request_message,
  const void * response_message)
{
  if (!allocator || !info) {
    return NULL;
  }
  onrobot_rg_msgs__srv__GripperPose_Event * event_msg = (onrobot_rg_msgs__srv__GripperPose_Event *)(allocator->allocate(sizeof(onrobot_rg_msgs__srv__GripperPose_Event), allocator->state));
  if (!onrobot_rg_msgs__srv__GripperPose_Event__init(event_msg)) {
    allocator->deallocate(event_msg, allocator->state);
    return NULL;
  }

  event_msg->info.event_type = info->event_type;
  event_msg->info.sequence_number = info->sequence_number;
  event_msg->info.stamp.sec = info->stamp_sec;
  event_msg->info.stamp.nanosec = info->stamp_nanosec;
  memcpy(event_msg->info.client_gid, info->client_gid, 16);
  if (request_message) {
    onrobot_rg_msgs__srv__GripperPose_Request__Sequence__init(
      &event_msg->request,
      1);
    if (!onrobot_rg_msgs__srv__GripperPose_Request__copy((const onrobot_rg_msgs__srv__GripperPose_Request *)(request_message), event_msg->request.data)) {
      allocator->deallocate(event_msg, allocator->state);
      return NULL;
    }
  }
  if (response_message) {
    onrobot_rg_msgs__srv__GripperPose_Response__Sequence__init(
      &event_msg->response,
      1);
    if (!onrobot_rg_msgs__srv__GripperPose_Response__copy((const onrobot_rg_msgs__srv__GripperPose_Response *)(response_message), event_msg->response.data)) {
      allocator->deallocate(event_msg, allocator->state);
      return NULL;
    }
  }
  return event_msg;
}

// Forward declare the get type support functions for this type.
bool
ROSIDL_TYPESUPPORT_INTERFACE__SERVICE_DESTROY_EVENT_MESSAGE_SYMBOL_NAME(
  rosidl_typesupport_c,
  onrobot_rg_msgs,
  srv,
  GripperPose
)(
  void * event_msg,
  rcutils_allocator_t * allocator)
{
  if (!allocator) {
    return false;
  }
  if (NULL == event_msg) {
    return false;
  }
  onrobot_rg_msgs__srv__GripperPose_Event * _event_msg = (onrobot_rg_msgs__srv__GripperPose_Event *)(event_msg);

  onrobot_rg_msgs__srv__GripperPose_Event__fini((onrobot_rg_msgs__srv__GripperPose_Event *)(_event_msg));
  if (_event_msg->request.data) {
    allocator->deallocate(_event_msg->request.data, allocator->state);
  }
  if (_event_msg->response.data) {
    allocator->deallocate(_event_msg->response.data, allocator->state);
  }
  allocator->deallocate(_event_msg, allocator->state);
  return true;
}

#ifdef __cplusplus
}
#endif
