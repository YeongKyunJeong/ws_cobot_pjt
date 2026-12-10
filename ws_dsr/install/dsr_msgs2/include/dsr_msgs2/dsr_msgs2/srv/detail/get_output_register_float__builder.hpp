// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from dsr_msgs2:srv/GetOutputRegisterFloat.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/get_output_register_float.hpp"


#ifndef DSR_MSGS2__SRV__DETAIL__GET_OUTPUT_REGISTER_FLOAT__BUILDER_HPP_
#define DSR_MSGS2__SRV__DETAIL__GET_OUTPUT_REGISTER_FLOAT__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "dsr_msgs2/srv/detail/get_output_register_float__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_GetOutputRegisterFloat_Request_timeout_ms
{
public:
  explicit Init_GetOutputRegisterFloat_Request_timeout_ms(::dsr_msgs2::srv::GetOutputRegisterFloat_Request & msg)
  : msg_(msg)
  {}
  ::dsr_msgs2::srv::GetOutputRegisterFloat_Request timeout_ms(::dsr_msgs2::srv::GetOutputRegisterFloat_Request::_timeout_ms_type arg)
  {
    msg_.timeout_ms = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::GetOutputRegisterFloat_Request msg_;
};

class Init_GetOutputRegisterFloat_Request_address
{
public:
  Init_GetOutputRegisterFloat_Request_address()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_GetOutputRegisterFloat_Request_timeout_ms address(::dsr_msgs2::srv::GetOutputRegisterFloat_Request::_address_type arg)
  {
    msg_.address = std::move(arg);
    return Init_GetOutputRegisterFloat_Request_timeout_ms(msg_);
  }

private:
  ::dsr_msgs2::srv::GetOutputRegisterFloat_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::GetOutputRegisterFloat_Request>()
{
  return dsr_msgs2::srv::builder::Init_GetOutputRegisterFloat_Request_address();
}

}  // namespace dsr_msgs2


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_GetOutputRegisterFloat_Response_value
{
public:
  explicit Init_GetOutputRegisterFloat_Response_value(::dsr_msgs2::srv::GetOutputRegisterFloat_Response & msg)
  : msg_(msg)
  {}
  ::dsr_msgs2::srv::GetOutputRegisterFloat_Response value(::dsr_msgs2::srv::GetOutputRegisterFloat_Response::_value_type arg)
  {
    msg_.value = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::GetOutputRegisterFloat_Response msg_;
};

class Init_GetOutputRegisterFloat_Response_success
{
public:
  Init_GetOutputRegisterFloat_Response_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_GetOutputRegisterFloat_Response_value success(::dsr_msgs2::srv::GetOutputRegisterFloat_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return Init_GetOutputRegisterFloat_Response_value(msg_);
  }

private:
  ::dsr_msgs2::srv::GetOutputRegisterFloat_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::GetOutputRegisterFloat_Response>()
{
  return dsr_msgs2::srv::builder::Init_GetOutputRegisterFloat_Response_success();
}

}  // namespace dsr_msgs2


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_GetOutputRegisterFloat_Event_response
{
public:
  explicit Init_GetOutputRegisterFloat_Event_response(::dsr_msgs2::srv::GetOutputRegisterFloat_Event & msg)
  : msg_(msg)
  {}
  ::dsr_msgs2::srv::GetOutputRegisterFloat_Event response(::dsr_msgs2::srv::GetOutputRegisterFloat_Event::_response_type arg)
  {
    msg_.response = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::GetOutputRegisterFloat_Event msg_;
};

class Init_GetOutputRegisterFloat_Event_request
{
public:
  explicit Init_GetOutputRegisterFloat_Event_request(::dsr_msgs2::srv::GetOutputRegisterFloat_Event & msg)
  : msg_(msg)
  {}
  Init_GetOutputRegisterFloat_Event_response request(::dsr_msgs2::srv::GetOutputRegisterFloat_Event::_request_type arg)
  {
    msg_.request = std::move(arg);
    return Init_GetOutputRegisterFloat_Event_response(msg_);
  }

private:
  ::dsr_msgs2::srv::GetOutputRegisterFloat_Event msg_;
};

class Init_GetOutputRegisterFloat_Event_info
{
public:
  Init_GetOutputRegisterFloat_Event_info()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_GetOutputRegisterFloat_Event_request info(::dsr_msgs2::srv::GetOutputRegisterFloat_Event::_info_type arg)
  {
    msg_.info = std::move(arg);
    return Init_GetOutputRegisterFloat_Event_request(msg_);
  }

private:
  ::dsr_msgs2::srv::GetOutputRegisterFloat_Event msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::GetOutputRegisterFloat_Event>()
{
  return dsr_msgs2::srv::builder::Init_GetOutputRegisterFloat_Event_info();
}

}  // namespace dsr_msgs2

#endif  // DSR_MSGS2__SRV__DETAIL__GET_OUTPUT_REGISTER_FLOAT__BUILDER_HPP_
