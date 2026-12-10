// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from dsr_msgs2:srv/ConfigCreateTcp.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/config_create_tcp.hpp"


#ifndef DSR_MSGS2__SRV__DETAIL__CONFIG_CREATE_TCP__BUILDER_HPP_
#define DSR_MSGS2__SRV__DETAIL__CONFIG_CREATE_TCP__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "dsr_msgs2/srv/detail/config_create_tcp__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_ConfigCreateTcp_Request_pos
{
public:
  explicit Init_ConfigCreateTcp_Request_pos(::dsr_msgs2::srv::ConfigCreateTcp_Request & msg)
  : msg_(msg)
  {}
  ::dsr_msgs2::srv::ConfigCreateTcp_Request pos(::dsr_msgs2::srv::ConfigCreateTcp_Request::_pos_type arg)
  {
    msg_.pos = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::ConfigCreateTcp_Request msg_;
};

class Init_ConfigCreateTcp_Request_name
{
public:
  Init_ConfigCreateTcp_Request_name()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ConfigCreateTcp_Request_pos name(::dsr_msgs2::srv::ConfigCreateTcp_Request::_name_type arg)
  {
    msg_.name = std::move(arg);
    return Init_ConfigCreateTcp_Request_pos(msg_);
  }

private:
  ::dsr_msgs2::srv::ConfigCreateTcp_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::ConfigCreateTcp_Request>()
{
  return dsr_msgs2::srv::builder::Init_ConfigCreateTcp_Request_name();
}

}  // namespace dsr_msgs2


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_ConfigCreateTcp_Response_success
{
public:
  Init_ConfigCreateTcp_Response_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::dsr_msgs2::srv::ConfigCreateTcp_Response success(::dsr_msgs2::srv::ConfigCreateTcp_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::ConfigCreateTcp_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::ConfigCreateTcp_Response>()
{
  return dsr_msgs2::srv::builder::Init_ConfigCreateTcp_Response_success();
}

}  // namespace dsr_msgs2


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_ConfigCreateTcp_Event_response
{
public:
  explicit Init_ConfigCreateTcp_Event_response(::dsr_msgs2::srv::ConfigCreateTcp_Event & msg)
  : msg_(msg)
  {}
  ::dsr_msgs2::srv::ConfigCreateTcp_Event response(::dsr_msgs2::srv::ConfigCreateTcp_Event::_response_type arg)
  {
    msg_.response = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::ConfigCreateTcp_Event msg_;
};

class Init_ConfigCreateTcp_Event_request
{
public:
  explicit Init_ConfigCreateTcp_Event_request(::dsr_msgs2::srv::ConfigCreateTcp_Event & msg)
  : msg_(msg)
  {}
  Init_ConfigCreateTcp_Event_response request(::dsr_msgs2::srv::ConfigCreateTcp_Event::_request_type arg)
  {
    msg_.request = std::move(arg);
    return Init_ConfigCreateTcp_Event_response(msg_);
  }

private:
  ::dsr_msgs2::srv::ConfigCreateTcp_Event msg_;
};

class Init_ConfigCreateTcp_Event_info
{
public:
  Init_ConfigCreateTcp_Event_info()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ConfigCreateTcp_Event_request info(::dsr_msgs2::srv::ConfigCreateTcp_Event::_info_type arg)
  {
    msg_.info = std::move(arg);
    return Init_ConfigCreateTcp_Event_request(msg_);
  }

private:
  ::dsr_msgs2::srv::ConfigCreateTcp_Event msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::ConfigCreateTcp_Event>()
{
  return dsr_msgs2::srv::builder::Init_ConfigCreateTcp_Event_info();
}

}  // namespace dsr_msgs2

#endif  // DSR_MSGS2__SRV__DETAIL__CONFIG_CREATE_TCP__BUILDER_HPP_
