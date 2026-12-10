// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from dsr_msgs2:srv/MoveStop.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/move_stop.hpp"


#ifndef DSR_MSGS2__SRV__DETAIL__MOVE_STOP__BUILDER_HPP_
#define DSR_MSGS2__SRV__DETAIL__MOVE_STOP__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "dsr_msgs2/srv/detail/move_stop__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_MoveStop_Request_stop_mode
{
public:
  Init_MoveStop_Request_stop_mode()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::dsr_msgs2::srv::MoveStop_Request stop_mode(::dsr_msgs2::srv::MoveStop_Request::_stop_mode_type arg)
  {
    msg_.stop_mode = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::MoveStop_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::MoveStop_Request>()
{
  return dsr_msgs2::srv::builder::Init_MoveStop_Request_stop_mode();
}

}  // namespace dsr_msgs2


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_MoveStop_Response_success
{
public:
  Init_MoveStop_Response_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::dsr_msgs2::srv::MoveStop_Response success(::dsr_msgs2::srv::MoveStop_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::MoveStop_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::MoveStop_Response>()
{
  return dsr_msgs2::srv::builder::Init_MoveStop_Response_success();
}

}  // namespace dsr_msgs2


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_MoveStop_Event_response
{
public:
  explicit Init_MoveStop_Event_response(::dsr_msgs2::srv::MoveStop_Event & msg)
  : msg_(msg)
  {}
  ::dsr_msgs2::srv::MoveStop_Event response(::dsr_msgs2::srv::MoveStop_Event::_response_type arg)
  {
    msg_.response = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::MoveStop_Event msg_;
};

class Init_MoveStop_Event_request
{
public:
  explicit Init_MoveStop_Event_request(::dsr_msgs2::srv::MoveStop_Event & msg)
  : msg_(msg)
  {}
  Init_MoveStop_Event_response request(::dsr_msgs2::srv::MoveStop_Event::_request_type arg)
  {
    msg_.request = std::move(arg);
    return Init_MoveStop_Event_response(msg_);
  }

private:
  ::dsr_msgs2::srv::MoveStop_Event msg_;
};

class Init_MoveStop_Event_info
{
public:
  Init_MoveStop_Event_info()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_MoveStop_Event_request info(::dsr_msgs2::srv::MoveStop_Event::_info_type arg)
  {
    msg_.info = std::move(arg);
    return Init_MoveStop_Event_request(msg_);
  }

private:
  ::dsr_msgs2::srv::MoveStop_Event msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::MoveStop_Event>()
{
  return dsr_msgs2::srv::builder::Init_MoveStop_Event_info();
}

}  // namespace dsr_msgs2

#endif  // DSR_MSGS2__SRV__DETAIL__MOVE_STOP__BUILDER_HPP_
