// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from dsr_msgs2:srv/GetCurrentRotm.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/get_current_rotm.hpp"


#ifndef DSR_MSGS2__SRV__DETAIL__GET_CURRENT_ROTM__BUILDER_HPP_
#define DSR_MSGS2__SRV__DETAIL__GET_CURRENT_ROTM__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "dsr_msgs2/srv/detail/get_current_rotm__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_GetCurrentRotm_Request_ref
{
public:
  Init_GetCurrentRotm_Request_ref()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::dsr_msgs2::srv::GetCurrentRotm_Request ref(::dsr_msgs2::srv::GetCurrentRotm_Request::_ref_type arg)
  {
    msg_.ref = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::GetCurrentRotm_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::GetCurrentRotm_Request>()
{
  return dsr_msgs2::srv::builder::Init_GetCurrentRotm_Request_ref();
}

}  // namespace dsr_msgs2


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_GetCurrentRotm_Response_success
{
public:
  explicit Init_GetCurrentRotm_Response_success(::dsr_msgs2::srv::GetCurrentRotm_Response & msg)
  : msg_(msg)
  {}
  ::dsr_msgs2::srv::GetCurrentRotm_Response success(::dsr_msgs2::srv::GetCurrentRotm_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::GetCurrentRotm_Response msg_;
};

class Init_GetCurrentRotm_Response_rot_matrix
{
public:
  Init_GetCurrentRotm_Response_rot_matrix()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_GetCurrentRotm_Response_success rot_matrix(::dsr_msgs2::srv::GetCurrentRotm_Response::_rot_matrix_type arg)
  {
    msg_.rot_matrix = std::move(arg);
    return Init_GetCurrentRotm_Response_success(msg_);
  }

private:
  ::dsr_msgs2::srv::GetCurrentRotm_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::GetCurrentRotm_Response>()
{
  return dsr_msgs2::srv::builder::Init_GetCurrentRotm_Response_rot_matrix();
}

}  // namespace dsr_msgs2


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_GetCurrentRotm_Event_response
{
public:
  explicit Init_GetCurrentRotm_Event_response(::dsr_msgs2::srv::GetCurrentRotm_Event & msg)
  : msg_(msg)
  {}
  ::dsr_msgs2::srv::GetCurrentRotm_Event response(::dsr_msgs2::srv::GetCurrentRotm_Event::_response_type arg)
  {
    msg_.response = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::GetCurrentRotm_Event msg_;
};

class Init_GetCurrentRotm_Event_request
{
public:
  explicit Init_GetCurrentRotm_Event_request(::dsr_msgs2::srv::GetCurrentRotm_Event & msg)
  : msg_(msg)
  {}
  Init_GetCurrentRotm_Event_response request(::dsr_msgs2::srv::GetCurrentRotm_Event::_request_type arg)
  {
    msg_.request = std::move(arg);
    return Init_GetCurrentRotm_Event_response(msg_);
  }

private:
  ::dsr_msgs2::srv::GetCurrentRotm_Event msg_;
};

class Init_GetCurrentRotm_Event_info
{
public:
  Init_GetCurrentRotm_Event_info()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_GetCurrentRotm_Event_request info(::dsr_msgs2::srv::GetCurrentRotm_Event::_info_type arg)
  {
    msg_.info = std::move(arg);
    return Init_GetCurrentRotm_Event_request(msg_);
  }

private:
  ::dsr_msgs2::srv::GetCurrentRotm_Event msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::GetCurrentRotm_Event>()
{
  return dsr_msgs2::srv::builder::Init_GetCurrentRotm_Event_info();
}

}  // namespace dsr_msgs2

#endif  // DSR_MSGS2__SRV__DETAIL__GET_CURRENT_ROTM__BUILDER_HPP_
