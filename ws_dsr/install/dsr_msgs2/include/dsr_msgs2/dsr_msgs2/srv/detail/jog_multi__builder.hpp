// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from dsr_msgs2:srv/JogMulti.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/jog_multi.hpp"


#ifndef DSR_MSGS2__SRV__DETAIL__JOG_MULTI__BUILDER_HPP_
#define DSR_MSGS2__SRV__DETAIL__JOG_MULTI__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "dsr_msgs2/srv/detail/jog_multi__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_JogMulti_Request_speed
{
public:
  explicit Init_JogMulti_Request_speed(::dsr_msgs2::srv::JogMulti_Request & msg)
  : msg_(msg)
  {}
  ::dsr_msgs2::srv::JogMulti_Request speed(::dsr_msgs2::srv::JogMulti_Request::_speed_type arg)
  {
    msg_.speed = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::JogMulti_Request msg_;
};

class Init_JogMulti_Request_move_reference
{
public:
  explicit Init_JogMulti_Request_move_reference(::dsr_msgs2::srv::JogMulti_Request & msg)
  : msg_(msg)
  {}
  Init_JogMulti_Request_speed move_reference(::dsr_msgs2::srv::JogMulti_Request::_move_reference_type arg)
  {
    msg_.move_reference = std::move(arg);
    return Init_JogMulti_Request_speed(msg_);
  }

private:
  ::dsr_msgs2::srv::JogMulti_Request msg_;
};

class Init_JogMulti_Request_jog_axis
{
public:
  Init_JogMulti_Request_jog_axis()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_JogMulti_Request_move_reference jog_axis(::dsr_msgs2::srv::JogMulti_Request::_jog_axis_type arg)
  {
    msg_.jog_axis = std::move(arg);
    return Init_JogMulti_Request_move_reference(msg_);
  }

private:
  ::dsr_msgs2::srv::JogMulti_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::JogMulti_Request>()
{
  return dsr_msgs2::srv::builder::Init_JogMulti_Request_jog_axis();
}

}  // namespace dsr_msgs2


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_JogMulti_Response_success
{
public:
  Init_JogMulti_Response_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::dsr_msgs2::srv::JogMulti_Response success(::dsr_msgs2::srv::JogMulti_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::JogMulti_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::JogMulti_Response>()
{
  return dsr_msgs2::srv::builder::Init_JogMulti_Response_success();
}

}  // namespace dsr_msgs2


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_JogMulti_Event_response
{
public:
  explicit Init_JogMulti_Event_response(::dsr_msgs2::srv::JogMulti_Event & msg)
  : msg_(msg)
  {}
  ::dsr_msgs2::srv::JogMulti_Event response(::dsr_msgs2::srv::JogMulti_Event::_response_type arg)
  {
    msg_.response = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::JogMulti_Event msg_;
};

class Init_JogMulti_Event_request
{
public:
  explicit Init_JogMulti_Event_request(::dsr_msgs2::srv::JogMulti_Event & msg)
  : msg_(msg)
  {}
  Init_JogMulti_Event_response request(::dsr_msgs2::srv::JogMulti_Event::_request_type arg)
  {
    msg_.request = std::move(arg);
    return Init_JogMulti_Event_response(msg_);
  }

private:
  ::dsr_msgs2::srv::JogMulti_Event msg_;
};

class Init_JogMulti_Event_info
{
public:
  Init_JogMulti_Event_info()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_JogMulti_Event_request info(::dsr_msgs2::srv::JogMulti_Event::_info_type arg)
  {
    msg_.info = std::move(arg);
    return Init_JogMulti_Event_request(msg_);
  }

private:
  ::dsr_msgs2::srv::JogMulti_Event msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::JogMulti_Event>()
{
  return dsr_msgs2::srv::builder::Init_JogMulti_Event_info();
}

}  // namespace dsr_msgs2

#endif  // DSR_MSGS2__SRV__DETAIL__JOG_MULTI__BUILDER_HPP_
