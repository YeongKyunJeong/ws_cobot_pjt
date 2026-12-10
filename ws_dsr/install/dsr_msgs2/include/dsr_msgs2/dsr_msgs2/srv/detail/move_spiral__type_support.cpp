// generated from rosidl_typesupport_introspection_cpp/resource/idl__type_support.cpp.em
// with input from dsr_msgs2:srv/MoveSpiral.idl
// generated code does not contain a copyright notice

#include "array"
#include "cstddef"
#include "string"
#include "vector"
#include "rosidl_runtime_c/message_type_support_struct.h"
#include "rosidl_typesupport_cpp/message_type_support.hpp"
#include "rosidl_typesupport_interface/macros.h"
#include "dsr_msgs2/srv/detail/move_spiral__functions.h"
#include "dsr_msgs2/srv/detail/move_spiral__struct.hpp"
#include "rosidl_typesupport_introspection_cpp/field_types.hpp"
#include "rosidl_typesupport_introspection_cpp/identifier.hpp"
#include "rosidl_typesupport_introspection_cpp/message_introspection.hpp"
#include "rosidl_typesupport_introspection_cpp/message_type_support_decl.hpp"
#include "rosidl_typesupport_introspection_cpp/visibility_control.h"

namespace dsr_msgs2
{

namespace srv
{

namespace rosidl_typesupport_introspection_cpp
{

void MoveSpiral_Request_init_function(
  void * message_memory, rosidl_runtime_cpp::MessageInitialization _init)
{
  new (message_memory) dsr_msgs2::srv::MoveSpiral_Request(_init);
}

void MoveSpiral_Request_fini_function(void * message_memory)
{
  auto typed_message = static_cast<dsr_msgs2::srv::MoveSpiral_Request *>(message_memory);
  typed_message->~MoveSpiral_Request();
}

size_t size_function__MoveSpiral_Request__target_pos(const void * untyped_member)
{
  (void)untyped_member;
  return 3;
}

const void * get_const_function__MoveSpiral_Request__target_pos(const void * untyped_member, size_t index)
{
  const auto & member =
    *reinterpret_cast<const std::array<double, 3> *>(untyped_member);
  return &member[index];
}

void * get_function__MoveSpiral_Request__target_pos(void * untyped_member, size_t index)
{
  auto & member =
    *reinterpret_cast<std::array<double, 3> *>(untyped_member);
  return &member[index];
}

void fetch_function__MoveSpiral_Request__target_pos(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const auto & item = *reinterpret_cast<const double *>(
    get_const_function__MoveSpiral_Request__target_pos(untyped_member, index));
  auto & value = *reinterpret_cast<double *>(untyped_value);
  value = item;
}

void assign_function__MoveSpiral_Request__target_pos(
  void * untyped_member, size_t index, const void * untyped_value)
{
  auto & item = *reinterpret_cast<double *>(
    get_function__MoveSpiral_Request__target_pos(untyped_member, index));
  const auto & value = *reinterpret_cast<const double *>(untyped_value);
  item = value;
}

size_t size_function__MoveSpiral_Request__vel(const void * untyped_member)
{
  (void)untyped_member;
  return 2;
}

const void * get_const_function__MoveSpiral_Request__vel(const void * untyped_member, size_t index)
{
  const auto & member =
    *reinterpret_cast<const std::array<double, 2> *>(untyped_member);
  return &member[index];
}

void * get_function__MoveSpiral_Request__vel(void * untyped_member, size_t index)
{
  auto & member =
    *reinterpret_cast<std::array<double, 2> *>(untyped_member);
  return &member[index];
}

void fetch_function__MoveSpiral_Request__vel(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const auto & item = *reinterpret_cast<const double *>(
    get_const_function__MoveSpiral_Request__vel(untyped_member, index));
  auto & value = *reinterpret_cast<double *>(untyped_value);
  value = item;
}

void assign_function__MoveSpiral_Request__vel(
  void * untyped_member, size_t index, const void * untyped_value)
{
  auto & item = *reinterpret_cast<double *>(
    get_function__MoveSpiral_Request__vel(untyped_member, index));
  const auto & value = *reinterpret_cast<const double *>(untyped_value);
  item = value;
}

size_t size_function__MoveSpiral_Request__acc(const void * untyped_member)
{
  (void)untyped_member;
  return 2;
}

const void * get_const_function__MoveSpiral_Request__acc(const void * untyped_member, size_t index)
{
  const auto & member =
    *reinterpret_cast<const std::array<double, 2> *>(untyped_member);
  return &member[index];
}

void * get_function__MoveSpiral_Request__acc(void * untyped_member, size_t index)
{
  auto & member =
    *reinterpret_cast<std::array<double, 2> *>(untyped_member);
  return &member[index];
}

void fetch_function__MoveSpiral_Request__acc(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const auto & item = *reinterpret_cast<const double *>(
    get_const_function__MoveSpiral_Request__acc(untyped_member, index));
  auto & value = *reinterpret_cast<double *>(untyped_value);
  value = item;
}

void assign_function__MoveSpiral_Request__acc(
  void * untyped_member, size_t index, const void * untyped_value)
{
  auto & item = *reinterpret_cast<double *>(
    get_function__MoveSpiral_Request__acc(untyped_member, index));
  const auto & value = *reinterpret_cast<const double *>(untyped_value);
  item = value;
}

static const ::rosidl_typesupport_introspection_cpp::MessageMember MoveSpiral_Request_message_member_array[13] = {
  {
    "revolution",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Request, revolution),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "max_radius",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Request, max_radius),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "max_length",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Request, max_length),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "target_pos",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    true,  // is array
    3,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Request, target_pos),  // bytes offset in struct
    nullptr,  // default value
    size_function__MoveSpiral_Request__target_pos,  // size() function pointer
    get_const_function__MoveSpiral_Request__target_pos,  // get_const(index) function pointer
    get_function__MoveSpiral_Request__target_pos,  // get(index) function pointer
    fetch_function__MoveSpiral_Request__target_pos,  // fetch(index, &value) function pointer
    assign_function__MoveSpiral_Request__target_pos,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "vel",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    true,  // is array
    2,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Request, vel),  // bytes offset in struct
    nullptr,  // default value
    size_function__MoveSpiral_Request__vel,  // size() function pointer
    get_const_function__MoveSpiral_Request__vel,  // get_const(index) function pointer
    get_function__MoveSpiral_Request__vel,  // get(index) function pointer
    fetch_function__MoveSpiral_Request__vel,  // fetch(index, &value) function pointer
    assign_function__MoveSpiral_Request__vel,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "acc",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    true,  // is array
    2,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Request, acc),  // bytes offset in struct
    nullptr,  // default value
    size_function__MoveSpiral_Request__acc,  // size() function pointer
    get_const_function__MoveSpiral_Request__acc,  // get_const(index) function pointer
    get_function__MoveSpiral_Request__acc,  // get(index) function pointer
    fetch_function__MoveSpiral_Request__acc,  // fetch(index, &value) function pointer
    assign_function__MoveSpiral_Request__acc,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "time",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_DOUBLE,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Request, time),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "task_axis",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_INT8,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Request, task_axis),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "ref",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_INT8,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Request, ref),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "mode",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_INT8,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Request, mode),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "spiral_dir",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_INT8,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Request, spiral_dir),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "rot_dir",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_INT8,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Request, rot_dir),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "sync_type",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_INT8,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Request, sync_type),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  }
};

static const ::rosidl_typesupport_introspection_cpp::MessageMembers MoveSpiral_Request_message_members = {
  "dsr_msgs2::srv",  // message namespace
  "MoveSpiral_Request",  // message name
  13,  // number of fields
  sizeof(dsr_msgs2::srv::MoveSpiral_Request),
  false,  // has_any_key_member_
  MoveSpiral_Request_message_member_array,  // message members
  MoveSpiral_Request_init_function,  // function to initialize message memory (memory has to be allocated)
  MoveSpiral_Request_fini_function  // function to terminate message instance (will not free memory)
};

static const rosidl_message_type_support_t MoveSpiral_Request_message_type_support_handle = {
  ::rosidl_typesupport_introspection_cpp::typesupport_identifier,
  &MoveSpiral_Request_message_members,
  get_message_typesupport_handle_function,
  &dsr_msgs2__srv__MoveSpiral_Request__get_type_hash,
  &dsr_msgs2__srv__MoveSpiral_Request__get_type_description,
  &dsr_msgs2__srv__MoveSpiral_Request__get_type_description_sources,
};

}  // namespace rosidl_typesupport_introspection_cpp

}  // namespace srv

}  // namespace dsr_msgs2


namespace rosidl_typesupport_introspection_cpp
{

template<>
ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
get_message_type_support_handle<dsr_msgs2::srv::MoveSpiral_Request>()
{
  return &::dsr_msgs2::srv::rosidl_typesupport_introspection_cpp::MoveSpiral_Request_message_type_support_handle;
}

}  // namespace rosidl_typesupport_introspection_cpp

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_cpp, dsr_msgs2, srv, MoveSpiral_Request)() {
  return &::dsr_msgs2::srv::rosidl_typesupport_introspection_cpp::MoveSpiral_Request_message_type_support_handle;
}

#ifdef __cplusplus
}
#endif

// already included above
// #include "array"
// already included above
// #include "cstddef"
// already included above
// #include "string"
// already included above
// #include "vector"
// already included above
// #include "rosidl_runtime_c/message_type_support_struct.h"
// already included above
// #include "rosidl_typesupport_cpp/message_type_support.hpp"
// already included above
// #include "rosidl_typesupport_interface/macros.h"
// already included above
// #include "dsr_msgs2/srv/detail/move_spiral__functions.h"
// already included above
// #include "dsr_msgs2/srv/detail/move_spiral__struct.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/field_types.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/identifier.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/message_introspection.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/message_type_support_decl.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/visibility_control.h"

namespace dsr_msgs2
{

namespace srv
{

namespace rosidl_typesupport_introspection_cpp
{

void MoveSpiral_Response_init_function(
  void * message_memory, rosidl_runtime_cpp::MessageInitialization _init)
{
  new (message_memory) dsr_msgs2::srv::MoveSpiral_Response(_init);
}

void MoveSpiral_Response_fini_function(void * message_memory)
{
  auto typed_message = static_cast<dsr_msgs2::srv::MoveSpiral_Response *>(message_memory);
  typed_message->~MoveSpiral_Response();
}

static const ::rosidl_typesupport_introspection_cpp::MessageMember MoveSpiral_Response_message_member_array[1] = {
  {
    "success",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_BOOLEAN,  // type
    0,  // upper bound of string
    nullptr,  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Response, success),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  }
};

static const ::rosidl_typesupport_introspection_cpp::MessageMembers MoveSpiral_Response_message_members = {
  "dsr_msgs2::srv",  // message namespace
  "MoveSpiral_Response",  // message name
  1,  // number of fields
  sizeof(dsr_msgs2::srv::MoveSpiral_Response),
  false,  // has_any_key_member_
  MoveSpiral_Response_message_member_array,  // message members
  MoveSpiral_Response_init_function,  // function to initialize message memory (memory has to be allocated)
  MoveSpiral_Response_fini_function  // function to terminate message instance (will not free memory)
};

static const rosidl_message_type_support_t MoveSpiral_Response_message_type_support_handle = {
  ::rosidl_typesupport_introspection_cpp::typesupport_identifier,
  &MoveSpiral_Response_message_members,
  get_message_typesupport_handle_function,
  &dsr_msgs2__srv__MoveSpiral_Response__get_type_hash,
  &dsr_msgs2__srv__MoveSpiral_Response__get_type_description,
  &dsr_msgs2__srv__MoveSpiral_Response__get_type_description_sources,
};

}  // namespace rosidl_typesupport_introspection_cpp

}  // namespace srv

}  // namespace dsr_msgs2


namespace rosidl_typesupport_introspection_cpp
{

template<>
ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
get_message_type_support_handle<dsr_msgs2::srv::MoveSpiral_Response>()
{
  return &::dsr_msgs2::srv::rosidl_typesupport_introspection_cpp::MoveSpiral_Response_message_type_support_handle;
}

}  // namespace rosidl_typesupport_introspection_cpp

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_cpp, dsr_msgs2, srv, MoveSpiral_Response)() {
  return &::dsr_msgs2::srv::rosidl_typesupport_introspection_cpp::MoveSpiral_Response_message_type_support_handle;
}

#ifdef __cplusplus
}
#endif

// already included above
// #include "array"
// already included above
// #include "cstddef"
// already included above
// #include "string"
// already included above
// #include "vector"
// already included above
// #include "rosidl_runtime_c/message_type_support_struct.h"
// already included above
// #include "rosidl_typesupport_cpp/message_type_support.hpp"
// already included above
// #include "rosidl_typesupport_interface/macros.h"
// already included above
// #include "dsr_msgs2/srv/detail/move_spiral__functions.h"
// already included above
// #include "dsr_msgs2/srv/detail/move_spiral__struct.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/field_types.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/identifier.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/message_introspection.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/message_type_support_decl.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/visibility_control.h"

namespace dsr_msgs2
{

namespace srv
{

namespace rosidl_typesupport_introspection_cpp
{

void MoveSpiral_Event_init_function(
  void * message_memory, rosidl_runtime_cpp::MessageInitialization _init)
{
  new (message_memory) dsr_msgs2::srv::MoveSpiral_Event(_init);
}

void MoveSpiral_Event_fini_function(void * message_memory)
{
  auto typed_message = static_cast<dsr_msgs2::srv::MoveSpiral_Event *>(message_memory);
  typed_message->~MoveSpiral_Event();
}

size_t size_function__MoveSpiral_Event__request(const void * untyped_member)
{
  const auto * member = reinterpret_cast<const std::vector<dsr_msgs2::srv::MoveSpiral_Request> *>(untyped_member);
  return member->size();
}

const void * get_const_function__MoveSpiral_Event__request(const void * untyped_member, size_t index)
{
  const auto & member =
    *reinterpret_cast<const std::vector<dsr_msgs2::srv::MoveSpiral_Request> *>(untyped_member);
  return &member[index];
}

void * get_function__MoveSpiral_Event__request(void * untyped_member, size_t index)
{
  auto & member =
    *reinterpret_cast<std::vector<dsr_msgs2::srv::MoveSpiral_Request> *>(untyped_member);
  return &member[index];
}

void fetch_function__MoveSpiral_Event__request(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const auto & item = *reinterpret_cast<const dsr_msgs2::srv::MoveSpiral_Request *>(
    get_const_function__MoveSpiral_Event__request(untyped_member, index));
  auto & value = *reinterpret_cast<dsr_msgs2::srv::MoveSpiral_Request *>(untyped_value);
  value = item;
}

void assign_function__MoveSpiral_Event__request(
  void * untyped_member, size_t index, const void * untyped_value)
{
  auto & item = *reinterpret_cast<dsr_msgs2::srv::MoveSpiral_Request *>(
    get_function__MoveSpiral_Event__request(untyped_member, index));
  const auto & value = *reinterpret_cast<const dsr_msgs2::srv::MoveSpiral_Request *>(untyped_value);
  item = value;
}

void resize_function__MoveSpiral_Event__request(void * untyped_member, size_t size)
{
  auto * member =
    reinterpret_cast<std::vector<dsr_msgs2::srv::MoveSpiral_Request> *>(untyped_member);
  member->resize(size);
}

size_t size_function__MoveSpiral_Event__response(const void * untyped_member)
{
  const auto * member = reinterpret_cast<const std::vector<dsr_msgs2::srv::MoveSpiral_Response> *>(untyped_member);
  return member->size();
}

const void * get_const_function__MoveSpiral_Event__response(const void * untyped_member, size_t index)
{
  const auto & member =
    *reinterpret_cast<const std::vector<dsr_msgs2::srv::MoveSpiral_Response> *>(untyped_member);
  return &member[index];
}

void * get_function__MoveSpiral_Event__response(void * untyped_member, size_t index)
{
  auto & member =
    *reinterpret_cast<std::vector<dsr_msgs2::srv::MoveSpiral_Response> *>(untyped_member);
  return &member[index];
}

void fetch_function__MoveSpiral_Event__response(
  const void * untyped_member, size_t index, void * untyped_value)
{
  const auto & item = *reinterpret_cast<const dsr_msgs2::srv::MoveSpiral_Response *>(
    get_const_function__MoveSpiral_Event__response(untyped_member, index));
  auto & value = *reinterpret_cast<dsr_msgs2::srv::MoveSpiral_Response *>(untyped_value);
  value = item;
}

void assign_function__MoveSpiral_Event__response(
  void * untyped_member, size_t index, const void * untyped_value)
{
  auto & item = *reinterpret_cast<dsr_msgs2::srv::MoveSpiral_Response *>(
    get_function__MoveSpiral_Event__response(untyped_member, index));
  const auto & value = *reinterpret_cast<const dsr_msgs2::srv::MoveSpiral_Response *>(untyped_value);
  item = value;
}

void resize_function__MoveSpiral_Event__response(void * untyped_member, size_t size)
{
  auto * member =
    reinterpret_cast<std::vector<dsr_msgs2::srv::MoveSpiral_Response> *>(untyped_member);
  member->resize(size);
}

static const ::rosidl_typesupport_introspection_cpp::MessageMember MoveSpiral_Event_message_member_array[3] = {
  {
    "info",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<service_msgs::msg::ServiceEventInfo>(),  // members of sub message
    false,  // is key
    false,  // is array
    0,  // array size
    false,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Event, info),  // bytes offset in struct
    nullptr,  // default value
    nullptr,  // size() function pointer
    nullptr,  // get_const(index) function pointer
    nullptr,  // get(index) function pointer
    nullptr,  // fetch(index, &value) function pointer
    nullptr,  // assign(index, value) function pointer
    nullptr  // resize(index) function pointer
  },
  {
    "request",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<dsr_msgs2::srv::MoveSpiral_Request>(),  // members of sub message
    false,  // is key
    true,  // is array
    1,  // array size
    true,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Event, request),  // bytes offset in struct
    nullptr,  // default value
    size_function__MoveSpiral_Event__request,  // size() function pointer
    get_const_function__MoveSpiral_Event__request,  // get_const(index) function pointer
    get_function__MoveSpiral_Event__request,  // get(index) function pointer
    fetch_function__MoveSpiral_Event__request,  // fetch(index, &value) function pointer
    assign_function__MoveSpiral_Event__request,  // assign(index, value) function pointer
    resize_function__MoveSpiral_Event__request  // resize(index) function pointer
  },
  {
    "response",  // name
    ::rosidl_typesupport_introspection_cpp::ROS_TYPE_MESSAGE,  // type
    0,  // upper bound of string
    ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<dsr_msgs2::srv::MoveSpiral_Response>(),  // members of sub message
    false,  // is key
    true,  // is array
    1,  // array size
    true,  // is upper bound
    offsetof(dsr_msgs2::srv::MoveSpiral_Event, response),  // bytes offset in struct
    nullptr,  // default value
    size_function__MoveSpiral_Event__response,  // size() function pointer
    get_const_function__MoveSpiral_Event__response,  // get_const(index) function pointer
    get_function__MoveSpiral_Event__response,  // get(index) function pointer
    fetch_function__MoveSpiral_Event__response,  // fetch(index, &value) function pointer
    assign_function__MoveSpiral_Event__response,  // assign(index, value) function pointer
    resize_function__MoveSpiral_Event__response  // resize(index) function pointer
  }
};

static const ::rosidl_typesupport_introspection_cpp::MessageMembers MoveSpiral_Event_message_members = {
  "dsr_msgs2::srv",  // message namespace
  "MoveSpiral_Event",  // message name
  3,  // number of fields
  sizeof(dsr_msgs2::srv::MoveSpiral_Event),
  false,  // has_any_key_member_
  MoveSpiral_Event_message_member_array,  // message members
  MoveSpiral_Event_init_function,  // function to initialize message memory (memory has to be allocated)
  MoveSpiral_Event_fini_function  // function to terminate message instance (will not free memory)
};

static const rosidl_message_type_support_t MoveSpiral_Event_message_type_support_handle = {
  ::rosidl_typesupport_introspection_cpp::typesupport_identifier,
  &MoveSpiral_Event_message_members,
  get_message_typesupport_handle_function,
  &dsr_msgs2__srv__MoveSpiral_Event__get_type_hash,
  &dsr_msgs2__srv__MoveSpiral_Event__get_type_description,
  &dsr_msgs2__srv__MoveSpiral_Event__get_type_description_sources,
};

}  // namespace rosidl_typesupport_introspection_cpp

}  // namespace srv

}  // namespace dsr_msgs2


namespace rosidl_typesupport_introspection_cpp
{

template<>
ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
get_message_type_support_handle<dsr_msgs2::srv::MoveSpiral_Event>()
{
  return &::dsr_msgs2::srv::rosidl_typesupport_introspection_cpp::MoveSpiral_Event_message_type_support_handle;
}

}  // namespace rosidl_typesupport_introspection_cpp

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_introspection_cpp, dsr_msgs2, srv, MoveSpiral_Event)() {
  return &::dsr_msgs2::srv::rosidl_typesupport_introspection_cpp::MoveSpiral_Event_message_type_support_handle;
}

#ifdef __cplusplus
}
#endif

// already included above
// #include "rosidl_typesupport_cpp/message_type_support.hpp"
#include "rosidl_typesupport_cpp/service_type_support.hpp"
// already included above
// #include "rosidl_typesupport_interface/macros.h"
// already included above
// #include "rosidl_typesupport_introspection_cpp/visibility_control.h"
// already included above
// #include "dsr_msgs2/srv/detail/move_spiral__functions.h"
// already included above
// #include "dsr_msgs2/srv/detail/move_spiral__struct.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/identifier.hpp"
// already included above
// #include "rosidl_typesupport_introspection_cpp/message_type_support_decl.hpp"
#include "rosidl_typesupport_introspection_cpp/service_introspection.hpp"
#include "rosidl_typesupport_introspection_cpp/service_type_support_decl.hpp"

namespace dsr_msgs2
{

namespace srv
{

namespace rosidl_typesupport_introspection_cpp
{

// this is intentionally not const to allow initialization later to prevent an initialization race
static ::rosidl_typesupport_introspection_cpp::ServiceMembers MoveSpiral_service_members = {
  "dsr_msgs2::srv",  // service namespace
  "MoveSpiral",  // service name
  // the following fields are initialized below on first access
  // see get_service_type_support_handle<dsr_msgs2::srv::MoveSpiral>()
  nullptr,  // request message
  nullptr,  // response message
  nullptr,  // event message
};

static const rosidl_service_type_support_t MoveSpiral_service_type_support_handle = {
  ::rosidl_typesupport_introspection_cpp::typesupport_identifier,
  &MoveSpiral_service_members,
  get_service_typesupport_handle_function,
  ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<dsr_msgs2::srv::MoveSpiral_Request>(),
  ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<dsr_msgs2::srv::MoveSpiral_Response>(),
  ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<dsr_msgs2::srv::MoveSpiral_Event>(),
  &::rosidl_typesupport_cpp::service_create_event_message<dsr_msgs2::srv::MoveSpiral>,
  &::rosidl_typesupport_cpp::service_destroy_event_message<dsr_msgs2::srv::MoveSpiral>,
  &dsr_msgs2__srv__MoveSpiral__get_type_hash,
  &dsr_msgs2__srv__MoveSpiral__get_type_description,
  &dsr_msgs2__srv__MoveSpiral__get_type_description_sources,
};

}  // namespace rosidl_typesupport_introspection_cpp

}  // namespace srv

}  // namespace dsr_msgs2


namespace rosidl_typesupport_introspection_cpp
{

template<>
ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_service_type_support_t *
get_service_type_support_handle<dsr_msgs2::srv::MoveSpiral>()
{
  // get a handle to the value to be returned
  auto service_type_support =
    &::dsr_msgs2::srv::rosidl_typesupport_introspection_cpp::MoveSpiral_service_type_support_handle;
  // get a non-const and properly typed version of the data void *
  auto service_members = const_cast<::rosidl_typesupport_introspection_cpp::ServiceMembers *>(
    static_cast<const ::rosidl_typesupport_introspection_cpp::ServiceMembers *>(
      service_type_support->data));
  // make sure all of the service_members are initialized
  // if they are not, initialize them
  if (
    service_members->request_members_ == nullptr ||
    service_members->response_members_ == nullptr ||
    service_members->event_members_ == nullptr)
  {
    // initialize the request_members_ with the static function from the external library
    service_members->request_members_ = static_cast<
      const ::rosidl_typesupport_introspection_cpp::MessageMembers *
      >(
      ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<
        ::dsr_msgs2::srv::MoveSpiral_Request
      >()->data
      );
    // initialize the response_members_ with the static function from the external library
    service_members->response_members_ = static_cast<
      const ::rosidl_typesupport_introspection_cpp::MessageMembers *
      >(
      ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<
        ::dsr_msgs2::srv::MoveSpiral_Response
      >()->data
      );
    // initialize the event_members_ with the static function from the external library
    service_members->event_members_ = static_cast<
      const ::rosidl_typesupport_introspection_cpp::MessageMembers *
      >(
      ::rosidl_typesupport_introspection_cpp::get_message_type_support_handle<
        ::dsr_msgs2::srv::MoveSpiral_Event
      >()->data
      );
  }
  // finally return the properly initialized service_type_support handle
  return service_type_support;
}

}  // namespace rosidl_typesupport_introspection_cpp

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_INTROSPECTION_CPP_PUBLIC
const rosidl_service_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__SERVICE_SYMBOL_NAME(rosidl_typesupport_introspection_cpp, dsr_msgs2, srv, MoveSpiral)() {
  return ::rosidl_typesupport_introspection_cpp::get_service_type_support_handle<dsr_msgs2::srv::MoveSpiral>();
}

#ifdef __cplusplus
}
#endif
