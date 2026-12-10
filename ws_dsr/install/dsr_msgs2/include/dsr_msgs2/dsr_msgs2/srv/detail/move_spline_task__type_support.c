// generated from rosidl_typesupport_introspection_c/resource/idl__type_support.c.em
// with input from dsr_msgs2:srv/MoveSplineTask.idl
// generated code does not contain a copyright notice

#include <stddef.h>
#include "dsr_msgs2/srv/detail/move_spline_task__rosidl_typesupport_introspection_c.h"
#include "dsr_msgs2/msg/rosidl_typesupport_introspection_c__visibility_control.h"
#include "rosidl_typesupport_introspection_c/field_types.h"
#include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/message_introspection.h"
#include "dsr_msgs2/srv/detail/move_spline_task__functions.h"
#include "dsr_msgs2/srv/detail/move_spline_task__struct.h"


// Include directives for member types
// Member `pos`
#include "std_msgs/msg/float64_multi_array.h"
// Member `pos`
#include "std_msgs/msg/detail/float64_multi_array__rosidl_typesupport_introspection_c.h"

#ifdef __cplusplus
extern "C"
{
#endif

void dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__MoveSplineTask_Request_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  dsr_msgs2__srv__MoveSplineTask_Request__init(message_memory);
}

void dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__MoveSplineTask_Request_fini_function(void * message_memory)
{
  dsr_msgs2__srv__MoveSplineTask_Request__fini(message_memory);
}

size_t dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__size_function__MoveSplineTask_Request__pos(
  const void * untyped_member)
{
  const std_msgs__msg__Float64MultiArray__Sequence * member =
    (const std_msgs__msg__Float64MultiArray__Sequence *)(untyped_member);
  return member->size;
}

const void * dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Request__pos(
  const void * untyped_member, size_t index)
{
  const std_msgs__msg__Float64MultiArray__Sequence * member =
    (const std_msgs__msg__Float64MultiArray__Sequence *)(untyped_member);
  return &member->data[index];
}

void * dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Request__pos(
  void * untyped_member, size_t index)
{
  std_msgs__msg__Float64MultiArray__Sequence * member =
    (std_msgs__msg__Float64MultiArray__Sequence *)(untyped_member);
  return &member->data[index];
}

void dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__fetch_function__MoveSplineTask_Request__pos(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const std_msgs__msg__Float64MultiArray * item =
    ((const std_msgs__msg__Float64MultiArray *)
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Request__pos(untyped_member, index));
  std_msgs__msg__Float64MultiArray * value =
    (std_msgs__msg__Float64MultiArray *)(untyped_value);
  *value = *item;
}

void dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__assign_function__MoveSplineTask_Request__pos(
  void * untyped_member, size_t index, const void * untyped_value)
{
  std_msgs__msg__Float64MultiArray * item =
    ((std_msgs__msg__Float64MultiArray *)
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Request__pos(untyped_member, index));
  const std_msgs__msg__Float64MultiArray * value =
    (const std_msgs__msg__Float64MultiArray *)(untyped_value);
  *item = *value;
}

bool dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__resize_function__MoveSplineTask_Request__pos(
  void * untyped_member, size_t size)
{
  std_msgs__msg__Float64MultiArray__Sequence * member =
    (std_msgs__msg__Float64MultiArray__Sequence *)(untyped_member);
  std_msgs__msg__Float64MultiArray__Sequence__fini(member);
  return std_msgs__msg__Float64MultiArray__Sequence__init(member, size);
}

size_t dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__size_function__MoveSplineTask_Request__vel(
  const void * untyped_member)
{
  (void)untyped_member;
  return 2;
}

const void * dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Request__vel(
  const void * untyped_member, size_t index)
{
  const double * member =
    (const double *)(untyped_member);
  return &member[index];
}

void * dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Request__vel(
  void * untyped_member, size_t index)
{
  double * member =
    (double *)(untyped_member);
  return &member[index];
}

void dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__fetch_function__MoveSplineTask_Request__vel(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const double * item =
    ((const double *)
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Request__vel(untyped_member, index));
  double * value =
    (double *)(untyped_value);
  *value = *item;
}

void dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__assign_function__MoveSplineTask_Request__vel(
  void * untyped_member, size_t index, const void * untyped_value)
{
  double * item =
    ((double *)
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Request__vel(untyped_member, index));
  const double * value =
    (const double *)(untyped_value);
  *item = *value;
}

size_t dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__size_function__MoveSplineTask_Request__acc(
  const void * untyped_member)
{
  (void)untyped_member;
  return 2;
}

const void * dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Request__acc(
  const void * untyped_member, size_t index)
{
  const double * member =
    (const double *)(untyped_member);
  return &member[index];
}

void * dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Request__acc(
  void * untyped_member, size_t index)
{
  double * member =
    (double *)(untyped_member);
  return &member[index];
}

void dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__fetch_function__MoveSplineTask_Request__acc(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const double * item =
    ((const double *)
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Request__acc(untyped_member, index));
  double * value =
    (double *)(untyped_value);
  *value = *item;
}

void dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__assign_function__MoveSplineTask_Request__acc(
  void * untyped_member, size_t index, const void * untyped_value)
{
  double * item =
    ((double *)
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Request__acc(untyped_member, index));
  const double * value =
    (const double *)(untyped_value);
  *item = *value;
}

static rosidl_typesupport_introspection_c__MessageMember dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__MoveSplineTask_Request_message_member_array[9] = {
  {
    "pos",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    true,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2__srv__MoveSplineTask_Request, pos),  // bytes offset in struct
    NULL,  // default value
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__size_function__MoveSplineTask_Request__pos,  // size() function pointer
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Request__pos,  // get_const(index) function pointer
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Request__pos,  // get(index) function pointer
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__fetch_function__MoveSplineTask_Request__pos,  // fetch(index, &value) function pointer
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__assign_function__MoveSplineTask_Request__pos,  // assign(index, value) function pointer
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__resize_function__MoveSplineTask_Request__pos  // resize(index) function pointer
  },
  {
    "pos_cnt",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_INT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2__srv__MoveSplineTask_Request, pos_cnt),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "vel",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    true,  // is array
    2,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2__srv__MoveSplineTask_Request, vel),  // bytes offset in struct
    NULL,  // default value
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__size_function__MoveSplineTask_Request__vel,  // size() function pointer
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Request__vel,  // get_const(index) function pointer
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Request__vel,  // get(index) function pointer
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__fetch_function__MoveSplineTask_Request__vel,  // fetch(index, &value) function pointer
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__assign_function__MoveSplineTask_Request__vel,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "acc",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    true,  // is array
    2,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2__srv__MoveSplineTask_Request, acc),  // bytes offset in struct
    NULL,  // default value
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__size_function__MoveSplineTask_Request__acc,  // size() function pointer
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Request__acc,  // get_const(index) function pointer
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Request__acc,  // get(index) function pointer
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__fetch_function__MoveSplineTask_Request__acc,  // fetch(index, &value) function pointer
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__assign_function__MoveSplineTask_Request__acc,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "time",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2__srv__MoveSplineTask_Request, time),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "ref",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_INT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2__srv__MoveSplineTask_Request, ref),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "mode",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_INT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2__srv__MoveSplineTask_Request, mode),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "opt",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_INT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2__srv__MoveSplineTask_Request, opt),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "sync_type",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_INT8,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2__srv__MoveSplineTask_Request, sync_type),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__MoveSplineTask_Request_message_members = {
  "dsr_msgs2__srv",  // message namespace
  "MoveSplineTask_Request",  // message name
  9,  // number of fields
  sizeof(dsr_msgs2__srv__MoveSplineTask_Request),
  false,  // has_any_key_member_
  dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__MoveSplineTask_Request_message_member_array,  // message members
  dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__MoveSplineTask_Request_init_function,  // function to initialize message memory (memory has to be allocated)
  dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__MoveSplineTask_Request_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__MoveSplineTask_Request_message_type_support_handle = {
  0,
  &dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__MoveSplineTask_Request_message_members,
  get_message_typesupport_handle_function,
  &dsr_msgs2__srv__MoveSplineTask_Request__get_type_hash,
  &dsr_msgs2__srv__MoveSplineTask_Request__get_type_description,
  &dsr_msgs2__srv__MoveSplineTask_Request__get_type_description_sources,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_dsr_msgs2
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, dsr_msgs2, srv, MoveSplineTask_Request)() {
  dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__MoveSplineTask_Request_message_member_array[0].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, std_msgs, msg, Float64MultiArray)();
  if (!dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__MoveSplineTask_Request_message_type_support_handle.typesupport_identifier) {
    dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__MoveSplineTask_Request_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__MoveSplineTask_Request_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif

// already included above
// #include <stddef.h>
// already included above
// #include "dsr_msgs2/srv/detail/move_spline_task__rosidl_typesupport_introspection_c.h"
// already included above
// #include "dsr_msgs2/msg/rosidl_typesupport_introspection_c__visibility_control.h"
// already included above
// #include "rosidl_typesupport_introspection_c/field_types.h"
// already included above
// #include "rosidl_typesupport_introspection_c/identifier.h"
// already included above
// #include "rosidl_typesupport_introspection_c/message_introspection.h"
// already included above
// #include "dsr_msgs2/srv/detail/move_spline_task__functions.h"
// already included above
// #include "dsr_msgs2/srv/detail/move_spline_task__struct.h"


#ifdef __cplusplus
extern "C"
{
#endif

void dsr_msgs2__srv__MoveSplineTask_Response__rosidl_typesupport_introspection_c__MoveSplineTask_Response_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  dsr_msgs2__srv__MoveSplineTask_Response__init(message_memory);
}

void dsr_msgs2__srv__MoveSplineTask_Response__rosidl_typesupport_introspection_c__MoveSplineTask_Response_fini_function(void * message_memory)
{
  dsr_msgs2__srv__MoveSplineTask_Response__fini(message_memory);
}

static rosidl_typesupport_introspection_c__MessageMember dsr_msgs2__srv__MoveSplineTask_Response__rosidl_typesupport_introspection_c__MoveSplineTask_Response_message_member_array[1] = {
  {
    "success",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_BOOLEAN,  // type
    0,  // upper bound of string
    NULL,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2__srv__MoveSplineTask_Response, success),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers dsr_msgs2__srv__MoveSplineTask_Response__rosidl_typesupport_introspection_c__MoveSplineTask_Response_message_members = {
  "dsr_msgs2__srv",  // message namespace
  "MoveSplineTask_Response",  // message name
  1,  // number of fields
  sizeof(dsr_msgs2__srv__MoveSplineTask_Response),
  false,  // has_any_key_member_
  dsr_msgs2__srv__MoveSplineTask_Response__rosidl_typesupport_introspection_c__MoveSplineTask_Response_message_member_array,  // message members
  dsr_msgs2__srv__MoveSplineTask_Response__rosidl_typesupport_introspection_c__MoveSplineTask_Response_init_function,  // function to initialize message memory (memory has to be allocated)
  dsr_msgs2__srv__MoveSplineTask_Response__rosidl_typesupport_introspection_c__MoveSplineTask_Response_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t dsr_msgs2__srv__MoveSplineTask_Response__rosidl_typesupport_introspection_c__MoveSplineTask_Response_message_type_support_handle = {
  0,
  &dsr_msgs2__srv__MoveSplineTask_Response__rosidl_typesupport_introspection_c__MoveSplineTask_Response_message_members,
  get_message_typesupport_handle_function,
  &dsr_msgs2__srv__MoveSplineTask_Response__get_type_hash,
  &dsr_msgs2__srv__MoveSplineTask_Response__get_type_description,
  &dsr_msgs2__srv__MoveSplineTask_Response__get_type_description_sources,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_dsr_msgs2
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, dsr_msgs2, srv, MoveSplineTask_Response)() {
  if (!dsr_msgs2__srv__MoveSplineTask_Response__rosidl_typesupport_introspection_c__MoveSplineTask_Response_message_type_support_handle.typesupport_identifier) {
    dsr_msgs2__srv__MoveSplineTask_Response__rosidl_typesupport_introspection_c__MoveSplineTask_Response_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &dsr_msgs2__srv__MoveSplineTask_Response__rosidl_typesupport_introspection_c__MoveSplineTask_Response_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif

// already included above
// #include <stddef.h>
// already included above
// #include "dsr_msgs2/srv/detail/move_spline_task__rosidl_typesupport_introspection_c.h"
// already included above
// #include "dsr_msgs2/msg/rosidl_typesupport_introspection_c__visibility_control.h"
// already included above
// #include "rosidl_typesupport_introspection_c/field_types.h"
// already included above
// #include "rosidl_typesupport_introspection_c/identifier.h"
// already included above
// #include "rosidl_typesupport_introspection_c/message_introspection.h"
// already included above
// #include "dsr_msgs2/srv/detail/move_spline_task__functions.h"
// already included above
// #include "dsr_msgs2/srv/detail/move_spline_task__struct.h"


// Include directives for member types
// Member `info`
#include "service_msgs/msg/service_event_info.h"
// Member `info`
#include "service_msgs/msg/detail/service_event_info__rosidl_typesupport_introspection_c.h"
// Member `request`
// Member `response`
#include "dsr_msgs2/srv/move_spline_task.h"
// Member `request`
// Member `response`
// already included above
// #include "dsr_msgs2/srv/detail/move_spline_task__rosidl_typesupport_introspection_c.h"

#ifdef __cplusplus
extern "C"
{
#endif

void dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_init_function(
  void * message_memory, enum rosidl_runtime_c__message_initialization _init)
{
  // TODO(karsten1987): initializers are not yet implemented for typesupport c
  // see https://github.com/ros2/ros2/issues/397
  (void) _init;
  dsr_msgs2__srv__MoveSplineTask_Event__init(message_memory);
}

void dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_fini_function(void * message_memory)
{
  dsr_msgs2__srv__MoveSplineTask_Event__fini(message_memory);
}

size_t dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__size_function__MoveSplineTask_Event__request(
  const void * untyped_member)
{
  const dsr_msgs2__srv__MoveSplineTask_Request__Sequence * member =
    (const dsr_msgs2__srv__MoveSplineTask_Request__Sequence *)(untyped_member);
  return member->size;
}

const void * dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Event__request(
  const void * untyped_member, size_t index)
{
  const dsr_msgs2__srv__MoveSplineTask_Request__Sequence * member =
    (const dsr_msgs2__srv__MoveSplineTask_Request__Sequence *)(untyped_member);
  return &member->data[index];
}

void * dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Event__request(
  void * untyped_member, size_t index)
{
  dsr_msgs2__srv__MoveSplineTask_Request__Sequence * member =
    (dsr_msgs2__srv__MoveSplineTask_Request__Sequence *)(untyped_member);
  return &member->data[index];
}

void dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__fetch_function__MoveSplineTask_Event__request(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const dsr_msgs2__srv__MoveSplineTask_Request * item =
    ((const dsr_msgs2__srv__MoveSplineTask_Request *)
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Event__request(untyped_member, index));
  dsr_msgs2__srv__MoveSplineTask_Request * value =
    (dsr_msgs2__srv__MoveSplineTask_Request *)(untyped_value);
  *value = *item;
}

void dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__assign_function__MoveSplineTask_Event__request(
  void * untyped_member, size_t index, const void * untyped_value)
{
  dsr_msgs2__srv__MoveSplineTask_Request * item =
    ((dsr_msgs2__srv__MoveSplineTask_Request *)
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Event__request(untyped_member, index));
  const dsr_msgs2__srv__MoveSplineTask_Request * value =
    (const dsr_msgs2__srv__MoveSplineTask_Request *)(untyped_value);
  *item = *value;
}

bool dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__resize_function__MoveSplineTask_Event__request(
  void * untyped_member, size_t size)
{
  dsr_msgs2__srv__MoveSplineTask_Request__Sequence * member =
    (dsr_msgs2__srv__MoveSplineTask_Request__Sequence *)(untyped_member);
  dsr_msgs2__srv__MoveSplineTask_Request__Sequence__fini(member);
  return dsr_msgs2__srv__MoveSplineTask_Request__Sequence__init(member, size);
}

size_t dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__size_function__MoveSplineTask_Event__response(
  const void * untyped_member)
{
  const dsr_msgs2__srv__MoveSplineTask_Response__Sequence * member =
    (const dsr_msgs2__srv__MoveSplineTask_Response__Sequence *)(untyped_member);
  return member->size;
}

const void * dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Event__response(
  const void * untyped_member, size_t index)
{
  const dsr_msgs2__srv__MoveSplineTask_Response__Sequence * member =
    (const dsr_msgs2__srv__MoveSplineTask_Response__Sequence *)(untyped_member);
  return &member->data[index];
}

void * dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Event__response(
  void * untyped_member, size_t index)
{
  dsr_msgs2__srv__MoveSplineTask_Response__Sequence * member =
    (dsr_msgs2__srv__MoveSplineTask_Response__Sequence *)(untyped_member);
  return &member->data[index];
}

void dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__fetch_function__MoveSplineTask_Event__response(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const dsr_msgs2__srv__MoveSplineTask_Response * item =
    ((const dsr_msgs2__srv__MoveSplineTask_Response *)
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Event__response(untyped_member, index));
  dsr_msgs2__srv__MoveSplineTask_Response * value =
    (dsr_msgs2__srv__MoveSplineTask_Response *)(untyped_value);
  *value = *item;
}

void dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__assign_function__MoveSplineTask_Event__response(
  void * untyped_member, size_t index, const void * untyped_value)
{
  dsr_msgs2__srv__MoveSplineTask_Response * item =
    ((dsr_msgs2__srv__MoveSplineTask_Response *)
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Event__response(untyped_member, index));
  const dsr_msgs2__srv__MoveSplineTask_Response * value =
    (const dsr_msgs2__srv__MoveSplineTask_Response *)(untyped_value);
  *item = *value;
}

bool dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__resize_function__MoveSplineTask_Event__response(
  void * untyped_member, size_t size)
{
  dsr_msgs2__srv__MoveSplineTask_Response__Sequence * member =
    (dsr_msgs2__srv__MoveSplineTask_Response__Sequence *)(untyped_member);
  dsr_msgs2__srv__MoveSplineTask_Response__Sequence__fini(member);
  return dsr_msgs2__srv__MoveSplineTask_Response__Sequence__init(member, size);
}

static rosidl_typesupport_introspection_c__MessageMember dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_message_member_array[3] = {
  {
    "info",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2__srv__MoveSplineTask_Event, info),  // bytes offset in struct
    NULL,  // default value
    NULL,  // size() function pointer
    NULL,  // get_const(index) function pointer
    NULL,  // get(index) function pointer
    NULL,  // fetch(index, &value) function pointer
    NULL,  // assign(index, value) function pointer
    NULL  // resize(index) function pointer
  },
  {
    "request",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    true,  // is array
    1,  // array size
    true,  // is upper bound
    offsetof(dsr_msgs2__srv__MoveSplineTask_Event, request),  // bytes offset in struct
    NULL,  // default value
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__size_function__MoveSplineTask_Event__request,  // size() function pointer
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Event__request,  // get_const(index) function pointer
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Event__request,  // get(index) function pointer
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__fetch_function__MoveSplineTask_Event__request,  // fetch(index, &value) function pointer
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__assign_function__MoveSplineTask_Event__request,  // assign(index, value) function pointer
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__resize_function__MoveSplineTask_Event__request  // resize(index) function pointer
  },
  {
    "response",  // name
    rosidl_typesupport_introspection_c__ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    NULL,  // members of sub message (initialized later)
    false,  // is key
    true,  // is array
    1,  // array size
    true,  // is upper bound
    offsetof(dsr_msgs2__srv__MoveSplineTask_Event, response),  // bytes offset in struct
    NULL,  // default value
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__size_function__MoveSplineTask_Event__response,  // size() function pointer
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__get_const_function__MoveSplineTask_Event__response,  // get_const(index) function pointer
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__get_function__MoveSplineTask_Event__response,  // get(index) function pointer
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__fetch_function__MoveSplineTask_Event__response,  // fetch(index, &value) function pointer
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__assign_function__MoveSplineTask_Event__response,  // assign(index, value) function pointer
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__resize_function__MoveSplineTask_Event__response  // resize(index) function pointer
  }
};

static const rosidl_typesupport_introspection_c__MessageMembers dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_message_members = {
  "dsr_msgs2__srv",  // message namespace
  "MoveSplineTask_Event",  // message name
  3,  // number of fields
  sizeof(dsr_msgs2__srv__MoveSplineTask_Event),
  false,  // has_any_key_member_
  dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_message_member_array,  // message members
  dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_init_function,  // function to initialize message memory (memory has to be allocated)
  dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_fini_function  // function to terminate message instance (will not free memory)
};

// this is not const since it must be initialized on first access
// since C does not allow non-integral compile-time constants
static rosidl_message_type_support_t dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_message_type_support_handle = {
  0,
  &dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_message_members,
  get_message_typesupport_handle_function,
  &dsr_msgs2__srv__MoveSplineTask_Event__get_type_hash,
  &dsr_msgs2__srv__MoveSplineTask_Event__get_type_description,
  &dsr_msgs2__srv__MoveSplineTask_Event__get_type_description_sources,
};

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_dsr_msgs2
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, dsr_msgs2, srv, MoveSplineTask_Event)() {
  dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_message_member_array[0].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, service_msgs, msg, ServiceEventInfo)();
  dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_message_member_array[1].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, dsr_msgs2, srv, MoveSplineTask_Request)();
  dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_message_member_array[2].members_ =
    ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, dsr_msgs2, srv, MoveSplineTask_Response)();
  if (!dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_message_type_support_handle.typesupport_identifier) {
    dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_message_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  return &dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_message_type_support_handle;
}
#ifdef __cplusplus
}
#endif

#include "rosidl_runtime_c/service_type_support_struct.h"
// already included above
// #include "dsr_msgs2/msg/rosidl_typesupport_introspection_c__visibility_control.h"
// already included above
// #include "dsr_msgs2/srv/detail/move_spline_task__rosidl_typesupport_introspection_c.h"
// already included above
// #include "rosidl_typesupport_introspection_c/identifier.h"
#include "rosidl_typesupport_introspection_c/service_introspection.h"

// this is intentionally not const to allow initialization later to prevent an initialization race
static rosidl_typesupport_introspection_c__ServiceMembers dsr_msgs2__srv__detail__move_spline_task__rosidl_typesupport_introspection_c__MoveSplineTask_service_members = {
  "dsr_msgs2__srv",  // service namespace
  "MoveSplineTask",  // service name
  // the following fields are initialized below on first access
  NULL,  // request message
  // dsr_msgs2__srv__detail__move_spline_task__rosidl_typesupport_introspection_c__MoveSplineTask_Request_message_type_support_handle,
  NULL,  // response message
  // dsr_msgs2__srv__detail__move_spline_task__rosidl_typesupport_introspection_c__MoveSplineTask_Response_message_type_support_handle
  NULL  // event_message
  // dsr_msgs2__srv__detail__move_spline_task__rosidl_typesupport_introspection_c__MoveSplineTask_Response_message_type_support_handle
};


static rosidl_service_type_support_t dsr_msgs2__srv__detail__move_spline_task__rosidl_typesupport_introspection_c__MoveSplineTask_service_type_support_handle = {
  0,
  &dsr_msgs2__srv__detail__move_spline_task__rosidl_typesupport_introspection_c__MoveSplineTask_service_members,
  get_service_typesupport_handle_function,
  &dsr_msgs2__srv__MoveSplineTask_Request__rosidl_typesupport_introspection_c__MoveSplineTask_Request_message_type_support_handle,
  &dsr_msgs2__srv__MoveSplineTask_Response__rosidl_typesupport_introspection_c__MoveSplineTask_Response_message_type_support_handle,
  &dsr_msgs2__srv__MoveSplineTask_Event__rosidl_typesupport_introspection_c__MoveSplineTask_Event_message_type_support_handle,
  ROSIDL_TYPESUPPORT_INTERFACE__SERVICE_CREATE_EVENT_MESSAGE_SYMBOL_NAME(
    rosidl_typesupport_c,
    dsr_msgs2,
    srv,
    MoveSplineTask
  ),
  ROSIDL_TYPESUPPORT_INTERFACE__SERVICE_DESTROY_EVENT_MESSAGE_SYMBOL_NAME(
    rosidl_typesupport_c,
    dsr_msgs2,
    srv,
    MoveSplineTask
  ),
  &dsr_msgs2__srv__MoveSplineTask__get_type_hash,
  &dsr_msgs2__srv__MoveSplineTask__get_type_description,
  &dsr_msgs2__srv__MoveSplineTask__get_type_description_sources,
};

// Forward declaration of message type support functions for service members
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, dsr_msgs2, srv, MoveSplineTask_Request)(void);

const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, dsr_msgs2, srv, MoveSplineTask_Response)(void);

const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, dsr_msgs2, srv, MoveSplineTask_Event)(void);

ROSIDL_TYPESUPPORT_INTROSPECTION_C_EXPORT_dsr_msgs2
const rosidl_service_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__SERVICE_SYMBOL_NAME(rosidl_typesupport_introspection_c, dsr_msgs2, srv, MoveSplineTask)(void) {
  if (!dsr_msgs2__srv__detail__move_spline_task__rosidl_typesupport_introspection_c__MoveSplineTask_service_type_support_handle.typesupport_identifier) {
    dsr_msgs2__srv__detail__move_spline_task__rosidl_typesupport_introspection_c__MoveSplineTask_service_type_support_handle.typesupport_identifier =
      rosidl_typesupport_introspection_c__identifier;
  }
  rosidl_typesupport_introspection_c__ServiceMembers * service_members =
    (rosidl_typesupport_introspection_c__ServiceMembers *)dsr_msgs2__srv__detail__move_spline_task__rosidl_typesupport_introspection_c__MoveSplineTask_service_type_support_handle.data;

  if (!service_members->request_members_) {
    service_members->request_members_ =
      (const rosidl_typesupport_introspection_c__MessageMembers *)
      ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, dsr_msgs2, srv, MoveSplineTask_Request)()->data;
  }
  if (!service_members->response_members_) {
    service_members->response_members_ =
      (const rosidl_typesupport_introspection_c__MessageMembers *)
      ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, dsr_msgs2, srv, MoveSplineTask_Response)()->data;
  }
  if (!service_members->event_members_) {
    service_members->event_members_ =
      (const rosidl_typesupport_introspection_c__MessageMembers *)
      ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_c, dsr_msgs2, srv, MoveSplineTask_Event)()->data;
  }

  return &dsr_msgs2__srv__detail__move_spline_task__rosidl_typesupport_introspection_c__MoveSplineTask_service_type_support_handle;
}
