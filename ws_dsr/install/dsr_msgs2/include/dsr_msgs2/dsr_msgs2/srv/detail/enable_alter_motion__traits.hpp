// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from dsr_msgs2:srv/EnableAlterMotion.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "dsr_msgs2/srv/enable_alter_motion.hpp"


#ifndef DSR_MSGS2__SRV__DETAIL__ENABLE_ALTER_MOTION__TRAITS_HPP_
#define DSR_MSGS2__SRV__DETAIL__ENABLE_ALTER_MOTION__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "dsr_msgs2/srv/detail/enable_alter_motion__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

namespace dsr_msgs2
{

namespace srv
{

inline void to_flow_style_yaml(
  const EnableAlterMotion_Request & msg,
  std::ostream & out)
{
  out << "{";
  // member: n
  {
    out << "n: ";
    rosidl_generator_traits::value_to_yaml(msg.n, out);
    out << ", ";
  }

  // member: mode
  {
    out << "mode: ";
    rosidl_generator_traits::value_to_yaml(msg.mode, out);
    out << ", ";
  }

  // member: ref
  {
    out << "ref: ";
    rosidl_generator_traits::value_to_yaml(msg.ref, out);
    out << ", ";
  }

  // member: limit_dpos
  {
    if (msg.limit_dpos.size() == 0) {
      out << "limit_dpos: []";
    } else {
      out << "limit_dpos: [";
      size_t pending_items = msg.limit_dpos.size();
      for (auto item : msg.limit_dpos) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
    out << ", ";
  }

  // member: limit_dpos_per
  {
    if (msg.limit_dpos_per.size() == 0) {
      out << "limit_dpos_per: []";
    } else {
      out << "limit_dpos_per: [";
      size_t pending_items = msg.limit_dpos_per.size();
      for (auto item : msg.limit_dpos_per) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const EnableAlterMotion_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: n
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "n: ";
    rosidl_generator_traits::value_to_yaml(msg.n, out);
    out << "\n";
  }

  // member: mode
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "mode: ";
    rosidl_generator_traits::value_to_yaml(msg.mode, out);
    out << "\n";
  }

  // member: ref
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "ref: ";
    rosidl_generator_traits::value_to_yaml(msg.ref, out);
    out << "\n";
  }

  // member: limit_dpos
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.limit_dpos.size() == 0) {
      out << "limit_dpos: []\n";
    } else {
      out << "limit_dpos:\n";
      for (auto item : msg.limit_dpos) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }

  // member: limit_dpos_per
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.limit_dpos_per.size() == 0) {
      out << "limit_dpos_per: []\n";
    } else {
      out << "limit_dpos_per:\n";
      for (auto item : msg.limit_dpos_per) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const EnableAlterMotion_Request & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace srv

}  // namespace dsr_msgs2

namespace rosidl_generator_traits
{

[[deprecated("use dsr_msgs2::srv::to_block_style_yaml() instead")]]
inline void to_yaml(
  const dsr_msgs2::srv::EnableAlterMotion_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  dsr_msgs2::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use dsr_msgs2::srv::to_yaml() instead")]]
inline std::string to_yaml(const dsr_msgs2::srv::EnableAlterMotion_Request & msg)
{
  return dsr_msgs2::srv::to_yaml(msg);
}

template<>
inline const char * data_type<dsr_msgs2::srv::EnableAlterMotion_Request>()
{
  return "dsr_msgs2::srv::EnableAlterMotion_Request";
}

template<>
inline const char * name<dsr_msgs2::srv::EnableAlterMotion_Request>()
{
  return "dsr_msgs2/srv/EnableAlterMotion_Request";
}

template<>
struct has_fixed_size<dsr_msgs2::srv::EnableAlterMotion_Request>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<dsr_msgs2::srv::EnableAlterMotion_Request>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<dsr_msgs2::srv::EnableAlterMotion_Request>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace dsr_msgs2
{

namespace srv
{

inline void to_flow_style_yaml(
  const EnableAlterMotion_Response & msg,
  std::ostream & out)
{
  out << "{";
  // member: success
  {
    out << "success: ";
    rosidl_generator_traits::value_to_yaml(msg.success, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const EnableAlterMotion_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: success
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "success: ";
    rosidl_generator_traits::value_to_yaml(msg.success, out);
    out << "\n";
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const EnableAlterMotion_Response & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace srv

}  // namespace dsr_msgs2

namespace rosidl_generator_traits
{

[[deprecated("use dsr_msgs2::srv::to_block_style_yaml() instead")]]
inline void to_yaml(
  const dsr_msgs2::srv::EnableAlterMotion_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  dsr_msgs2::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use dsr_msgs2::srv::to_yaml() instead")]]
inline std::string to_yaml(const dsr_msgs2::srv::EnableAlterMotion_Response & msg)
{
  return dsr_msgs2::srv::to_yaml(msg);
}

template<>
inline const char * data_type<dsr_msgs2::srv::EnableAlterMotion_Response>()
{
  return "dsr_msgs2::srv::EnableAlterMotion_Response";
}

template<>
inline const char * name<dsr_msgs2::srv::EnableAlterMotion_Response>()
{
  return "dsr_msgs2/srv/EnableAlterMotion_Response";
}

template<>
struct has_fixed_size<dsr_msgs2::srv::EnableAlterMotion_Response>
  : std::integral_constant<bool, true> {};

template<>
struct has_bounded_size<dsr_msgs2::srv::EnableAlterMotion_Response>
  : std::integral_constant<bool, true> {};

template<>
struct is_message<dsr_msgs2::srv::EnableAlterMotion_Response>
  : std::true_type {};

}  // namespace rosidl_generator_traits

// Include directives for member types
// Member 'info'
#include "service_msgs/msg/detail/service_event_info__traits.hpp"

namespace dsr_msgs2
{

namespace srv
{

inline void to_flow_style_yaml(
  const EnableAlterMotion_Event & msg,
  std::ostream & out)
{
  out << "{";
  // member: info
  {
    out << "info: ";
    to_flow_style_yaml(msg.info, out);
    out << ", ";
  }

  // member: request
  {
    if (msg.request.size() == 0) {
      out << "request: []";
    } else {
      out << "request: [";
      size_t pending_items = msg.request.size();
      for (auto item : msg.request) {
        to_flow_style_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
    out << ", ";
  }

  // member: response
  {
    if (msg.response.size() == 0) {
      out << "response: []";
    } else {
      out << "response: [";
      size_t pending_items = msg.response.size();
      for (auto item : msg.response) {
        to_flow_style_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const EnableAlterMotion_Event & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: info
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "info:\n";
    to_block_style_yaml(msg.info, out, indentation + 2);
  }

  // member: request
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.request.size() == 0) {
      out << "request: []\n";
    } else {
      out << "request:\n";
      for (auto item : msg.request) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "-\n";
        to_block_style_yaml(item, out, indentation + 2);
      }
    }
  }

  // member: response
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.response.size() == 0) {
      out << "response: []\n";
    } else {
      out << "response:\n";
      for (auto item : msg.response) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "-\n";
        to_block_style_yaml(item, out, indentation + 2);
      }
    }
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const EnableAlterMotion_Event & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace srv

}  // namespace dsr_msgs2

namespace rosidl_generator_traits
{

[[deprecated("use dsr_msgs2::srv::to_block_style_yaml() instead")]]
inline void to_yaml(
  const dsr_msgs2::srv::EnableAlterMotion_Event & msg,
  std::ostream & out, size_t indentation = 0)
{
  dsr_msgs2::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use dsr_msgs2::srv::to_yaml() instead")]]
inline std::string to_yaml(const dsr_msgs2::srv::EnableAlterMotion_Event & msg)
{
  return dsr_msgs2::srv::to_yaml(msg);
}

template<>
inline const char * data_type<dsr_msgs2::srv::EnableAlterMotion_Event>()
{
  return "dsr_msgs2::srv::EnableAlterMotion_Event";
}

template<>
inline const char * name<dsr_msgs2::srv::EnableAlterMotion_Event>()
{
  return "dsr_msgs2/srv/EnableAlterMotion_Event";
}

template<>
struct has_fixed_size<dsr_msgs2::srv::EnableAlterMotion_Event>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<dsr_msgs2::srv::EnableAlterMotion_Event>
  : std::integral_constant<bool, has_bounded_size<dsr_msgs2::srv::EnableAlterMotion_Request>::value && has_bounded_size<dsr_msgs2::srv::EnableAlterMotion_Response>::value && has_bounded_size<service_msgs::msg::ServiceEventInfo>::value> {};

template<>
struct is_message<dsr_msgs2::srv::EnableAlterMotion_Event>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<dsr_msgs2::srv::EnableAlterMotion>()
{
  return "dsr_msgs2::srv::EnableAlterMotion";
}

template<>
inline const char * name<dsr_msgs2::srv::EnableAlterMotion>()
{
  return "dsr_msgs2/srv/EnableAlterMotion";
}

template<>
struct has_fixed_size<dsr_msgs2::srv::EnableAlterMotion>
  : std::integral_constant<
    bool,
    has_fixed_size<dsr_msgs2::srv::EnableAlterMotion_Request>::value &&
    has_fixed_size<dsr_msgs2::srv::EnableAlterMotion_Response>::value
  >
{
};

template<>
struct has_bounded_size<dsr_msgs2::srv::EnableAlterMotion>
  : std::integral_constant<
    bool,
    has_bounded_size<dsr_msgs2::srv::EnableAlterMotion_Request>::value &&
    has_bounded_size<dsr_msgs2::srv::EnableAlterMotion_Response>::value
  >
{
};

template<>
struct is_service<dsr_msgs2::srv::EnableAlterMotion>
  : std::true_type
{
};

template<>
struct is_service_request<dsr_msgs2::srv::EnableAlterMotion_Request>
  : std::true_type
{
};

template<>
struct is_service_response<dsr_msgs2::srv::EnableAlterMotion_Response>
  : std::true_type
{
};

}  // namespace rosidl_generator_traits

#endif  // DSR_MSGS2__SRV__DETAIL__ENABLE_ALTER_MOTION__TRAITS_HPP_
