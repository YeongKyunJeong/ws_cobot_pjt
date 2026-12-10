// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from dsr_msgs2:srv/ChangeCollisionSensitivity.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/change_collision_sensitivity.hpp"


#ifndef DSR_MSGS2__SRV__DETAIL__CHANGE_COLLISION_SENSITIVITY__BUILDER_HPP_
#define DSR_MSGS2__SRV__DETAIL__CHANGE_COLLISION_SENSITIVITY__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "dsr_msgs2/srv/detail/change_collision_sensitivity__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_ChangeCollisionSensitivity_Request_sensitivity
{
public:
  Init_ChangeCollisionSensitivity_Request_sensitivity()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::dsr_msgs2::srv::ChangeCollisionSensitivity_Request sensitivity(::dsr_msgs2::srv::ChangeCollisionSensitivity_Request::_sensitivity_type arg)
  {
    msg_.sensitivity = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::ChangeCollisionSensitivity_Request msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::ChangeCollisionSensitivity_Request>()
{
  return dsr_msgs2::srv::builder::Init_ChangeCollisionSensitivity_Request_sensitivity();
}

}  // namespace dsr_msgs2


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_ChangeCollisionSensitivity_Response_success
{
public:
  Init_ChangeCollisionSensitivity_Response_success()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  ::dsr_msgs2::srv::ChangeCollisionSensitivity_Response success(::dsr_msgs2::srv::ChangeCollisionSensitivity_Response::_success_type arg)
  {
    msg_.success = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::ChangeCollisionSensitivity_Response msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::ChangeCollisionSensitivity_Response>()
{
  return dsr_msgs2::srv::builder::Init_ChangeCollisionSensitivity_Response_success();
}

}  // namespace dsr_msgs2


namespace dsr_msgs2
{

namespace srv
{

namespace builder
{

class Init_ChangeCollisionSensitivity_Event_response
{
public:
  explicit Init_ChangeCollisionSensitivity_Event_response(::dsr_msgs2::srv::ChangeCollisionSensitivity_Event & msg)
  : msg_(msg)
  {}
  ::dsr_msgs2::srv::ChangeCollisionSensitivity_Event response(::dsr_msgs2::srv::ChangeCollisionSensitivity_Event::_response_type arg)
  {
    msg_.response = std::move(arg);
    return std::move(msg_);
  }

private:
  ::dsr_msgs2::srv::ChangeCollisionSensitivity_Event msg_;
};

class Init_ChangeCollisionSensitivity_Event_request
{
public:
  explicit Init_ChangeCollisionSensitivity_Event_request(::dsr_msgs2::srv::ChangeCollisionSensitivity_Event & msg)
  : msg_(msg)
  {}
  Init_ChangeCollisionSensitivity_Event_response request(::dsr_msgs2::srv::ChangeCollisionSensitivity_Event::_request_type arg)
  {
    msg_.request = std::move(arg);
    return Init_ChangeCollisionSensitivity_Event_response(msg_);
  }

private:
  ::dsr_msgs2::srv::ChangeCollisionSensitivity_Event msg_;
};

class Init_ChangeCollisionSensitivity_Event_info
{
public:
  Init_ChangeCollisionSensitivity_Event_info()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_ChangeCollisionSensitivity_Event_request info(::dsr_msgs2::srv::ChangeCollisionSensitivity_Event::_info_type arg)
  {
    msg_.info = std::move(arg);
    return Init_ChangeCollisionSensitivity_Event_request(msg_);
  }

private:
  ::dsr_msgs2::srv::ChangeCollisionSensitivity_Event msg_;
};

}  // namespace builder

}  // namespace srv

template<typename MessageType>
auto build();

template<>
inline
auto build<::dsr_msgs2::srv::ChangeCollisionSensitivity_Event>()
{
  return dsr_msgs2::srv::builder::Init_ChangeCollisionSensitivity_Event_info();
}

}  // namespace dsr_msgs2

#endif  // DSR_MSGS2__SRV__DETAIL__CHANGE_COLLISION_SENSITIVITY__BUILDER_HPP_
