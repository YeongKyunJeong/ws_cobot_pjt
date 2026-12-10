// generated from rosidl_generator_cpp/resource/idl__struct.hpp.em
// with input from dsr_msgs2:srv/CheckOrientationCondition2.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/check_orientation_condition2.hpp"


#ifndef DSR_MSGS2__SRV__DETAIL__CHECK_ORIENTATION_CONDITION2__STRUCT_HPP_
#define DSR_MSGS2__SRV__DETAIL__CHECK_ORIENTATION_CONDITION2__STRUCT_HPP_

#include <algorithm>
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "rosidl_runtime_cpp/bounded_vector.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


#ifndef _WIN32
# define DEPRECATED__dsr_msgs2__srv__CheckOrientationCondition2_Request __attribute__((deprecated))
#else
# define DEPRECATED__dsr_msgs2__srv__CheckOrientationCondition2_Request __declspec(deprecated)
#endif

namespace dsr_msgs2
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct CheckOrientationCondition2_Request_
{
  using Type = CheckOrientationCondition2_Request_<ContainerAllocator>;

  explicit CheckOrientationCondition2_Request_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->axis = 0;
      this->min = 0.0;
      this->max = 0.0;
      this->ref = 0;
      this->mode = 0;
      std::fill<typename std::array<double, 6>::iterator, double>(this->pos.begin(), this->pos.end(), 0.0);
    }
  }

  explicit CheckOrientationCondition2_Request_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : pos(_alloc)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->axis = 0;
      this->min = 0.0;
      this->max = 0.0;
      this->ref = 0;
      this->mode = 0;
      std::fill<typename std::array<double, 6>::iterator, double>(this->pos.begin(), this->pos.end(), 0.0);
    }
  }

  // field types and members
  using _axis_type =
    int8_t;
  _axis_type axis;
  using _min_type =
    double;
  _min_type min;
  using _max_type =
    double;
  _max_type max;
  using _ref_type =
    int8_t;
  _ref_type ref;
  using _mode_type =
    int8_t;
  _mode_type mode;
  using _pos_type =
    std::array<double, 6>;
  _pos_type pos;

  // setters for named parameter idiom
  Type & set__axis(
    const int8_t & _arg)
  {
    this->axis = _arg;
    return *this;
  }
  Type & set__min(
    const double & _arg)
  {
    this->min = _arg;
    return *this;
  }
  Type & set__max(
    const double & _arg)
  {
    this->max = _arg;
    return *this;
  }
  Type & set__ref(
    const int8_t & _arg)
  {
    this->ref = _arg;
    return *this;
  }
  Type & set__mode(
    const int8_t & _arg)
  {
    this->mode = _arg;
    return *this;
  }
  Type & set__pos(
    const std::array<double, 6> & _arg)
  {
    this->pos = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator> *;
  using ConstRawPtr =
    const dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__dsr_msgs2__srv__CheckOrientationCondition2_Request
    std::shared_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__dsr_msgs2__srv__CheckOrientationCondition2_Request
    std::shared_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const CheckOrientationCondition2_Request_ & other) const
  {
    if (this->axis != other.axis) {
      return false;
    }
    if (this->min != other.min) {
      return false;
    }
    if (this->max != other.max) {
      return false;
    }
    if (this->ref != other.ref) {
      return false;
    }
    if (this->mode != other.mode) {
      return false;
    }
    if (this->pos != other.pos) {
      return false;
    }
    return true;
  }
  bool operator!=(const CheckOrientationCondition2_Request_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct CheckOrientationCondition2_Request_

// alias to use template instance with default allocator
using CheckOrientationCondition2_Request =
  dsr_msgs2::srv::CheckOrientationCondition2_Request_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace dsr_msgs2


#ifndef _WIN32
# define DEPRECATED__dsr_msgs2__srv__CheckOrientationCondition2_Response __attribute__((deprecated))
#else
# define DEPRECATED__dsr_msgs2__srv__CheckOrientationCondition2_Response __declspec(deprecated)
#endif

namespace dsr_msgs2
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct CheckOrientationCondition2_Response_
{
  using Type = CheckOrientationCondition2_Response_<ContainerAllocator>;

  explicit CheckOrientationCondition2_Response_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->success = false;
    }
  }

  explicit CheckOrientationCondition2_Response_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  {
    (void)_alloc;
    if (rosidl_runtime_cpp::MessageInitialization::ALL == _init ||
      rosidl_runtime_cpp::MessageInitialization::ZERO == _init)
    {
      this->success = false;
    }
  }

  // field types and members
  using _success_type =
    bool;
  _success_type success;

  // setters for named parameter idiom
  Type & set__success(
    const bool & _arg)
  {
    this->success = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator> *;
  using ConstRawPtr =
    const dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__dsr_msgs2__srv__CheckOrientationCondition2_Response
    std::shared_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__dsr_msgs2__srv__CheckOrientationCondition2_Response
    std::shared_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const CheckOrientationCondition2_Response_ & other) const
  {
    if (this->success != other.success) {
      return false;
    }
    return true;
  }
  bool operator!=(const CheckOrientationCondition2_Response_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct CheckOrientationCondition2_Response_

// alias to use template instance with default allocator
using CheckOrientationCondition2_Response =
  dsr_msgs2::srv::CheckOrientationCondition2_Response_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace dsr_msgs2


// Include directives for member types
// Member 'info'
#include "service_msgs/msg/detail/service_event_info__struct.hpp"

#ifndef _WIN32
# define DEPRECATED__dsr_msgs2__srv__CheckOrientationCondition2_Event __attribute__((deprecated))
#else
# define DEPRECATED__dsr_msgs2__srv__CheckOrientationCondition2_Event __declspec(deprecated)
#endif

namespace dsr_msgs2
{

namespace srv
{

// message struct
template<class ContainerAllocator>
struct CheckOrientationCondition2_Event_
{
  using Type = CheckOrientationCondition2_Event_<ContainerAllocator>;

  explicit CheckOrientationCondition2_Event_(rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : info(_init)
  {
    (void)_init;
  }

  explicit CheckOrientationCondition2_Event_(const ContainerAllocator & _alloc, rosidl_runtime_cpp::MessageInitialization _init = rosidl_runtime_cpp::MessageInitialization::ALL)
  : info(_alloc, _init)
  {
    (void)_init;
  }

  // field types and members
  using _info_type =
    service_msgs::msg::ServiceEventInfo_<ContainerAllocator>;
  _info_type info;
  using _request_type =
    rosidl_runtime_cpp::BoundedVector<dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator>, 1, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator>>>;
  _request_type request;
  using _response_type =
    rosidl_runtime_cpp::BoundedVector<dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator>, 1, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator>>>;
  _response_type response;

  // setters for named parameter idiom
  Type & set__info(
    const service_msgs::msg::ServiceEventInfo_<ContainerAllocator> & _arg)
  {
    this->info = _arg;
    return *this;
  }
  Type & set__request(
    const rosidl_runtime_cpp::BoundedVector<dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator>, 1, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<dsr_msgs2::srv::CheckOrientationCondition2_Request_<ContainerAllocator>>> & _arg)
  {
    this->request = _arg;
    return *this;
  }
  Type & set__response(
    const rosidl_runtime_cpp::BoundedVector<dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator>, 1, typename std::allocator_traits<ContainerAllocator>::template rebind_alloc<dsr_msgs2::srv::CheckOrientationCondition2_Response_<ContainerAllocator>>> & _arg)
  {
    this->response = _arg;
    return *this;
  }

  // constant declarations

  // pointer types
  using RawPtr =
    dsr_msgs2::srv::CheckOrientationCondition2_Event_<ContainerAllocator> *;
  using ConstRawPtr =
    const dsr_msgs2::srv::CheckOrientationCondition2_Event_<ContainerAllocator> *;
  using SharedPtr =
    std::shared_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Event_<ContainerAllocator>>;
  using ConstSharedPtr =
    std::shared_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Event_<ContainerAllocator> const>;

  template<typename Deleter = std::default_delete<
      dsr_msgs2::srv::CheckOrientationCondition2_Event_<ContainerAllocator>>>
  using UniquePtrWithDeleter =
    std::unique_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Event_<ContainerAllocator>, Deleter>;

  using UniquePtr = UniquePtrWithDeleter<>;

  template<typename Deleter = std::default_delete<
      dsr_msgs2::srv::CheckOrientationCondition2_Event_<ContainerAllocator>>>
  using ConstUniquePtrWithDeleter =
    std::unique_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Event_<ContainerAllocator> const, Deleter>;
  using ConstUniquePtr = ConstUniquePtrWithDeleter<>;

  using WeakPtr =
    std::weak_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Event_<ContainerAllocator>>;
  using ConstWeakPtr =
    std::weak_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Event_<ContainerAllocator> const>;

  // pointer types similar to ROS 1, use SharedPtr / ConstSharedPtr instead
  // NOTE: Can't use 'using' here because GNU C++ can't parse attributes properly
  typedef DEPRECATED__dsr_msgs2__srv__CheckOrientationCondition2_Event
    std::shared_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Event_<ContainerAllocator>>
    Ptr;
  typedef DEPRECATED__dsr_msgs2__srv__CheckOrientationCondition2_Event
    std::shared_ptr<dsr_msgs2::srv::CheckOrientationCondition2_Event_<ContainerAllocator> const>
    ConstPtr;

  // comparison operators
  bool operator==(const CheckOrientationCondition2_Event_ & other) const
  {
    if (this->info != other.info) {
      return false;
    }
    if (this->request != other.request) {
      return false;
    }
    if (this->response != other.response) {
      return false;
    }
    return true;
  }
  bool operator!=(const CheckOrientationCondition2_Event_ & other) const
  {
    return !this->operator==(other);
  }
};  // struct CheckOrientationCondition2_Event_

// alias to use template instance with default allocator
using CheckOrientationCondition2_Event =
  dsr_msgs2::srv::CheckOrientationCondition2_Event_<std::allocator<void>>;

// constant definitions

}  // namespace srv

}  // namespace dsr_msgs2

namespace dsr_msgs2
{

namespace srv
{

struct CheckOrientationCondition2
{
  using Request = dsr_msgs2::srv::CheckOrientationCondition2_Request;
  using Response = dsr_msgs2::srv::CheckOrientationCondition2_Response;
  using Event = dsr_msgs2::srv::CheckOrientationCondition2_Event;
};

}  // namespace srv

}  // namespace dsr_msgs2

#endif  // DSR_MSGS2__SRV__DETAIL__CHECK_ORIENTATION_CONDITION2__STRUCT_HPP_
