#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};



#[link(name = "onrobot_rg_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__onrobot_rg_msgs__srv__SetCommand_Request() -> *const std::ffi::c_void;
}

#[link(name = "onrobot_rg_msgs__rosidl_generator_c")]
extern "C" {
    fn onrobot_rg_msgs__srv__SetCommand_Request__init(msg: *mut SetCommand_Request) -> bool;
    fn onrobot_rg_msgs__srv__SetCommand_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<SetCommand_Request>, size: usize) -> bool;
    fn onrobot_rg_msgs__srv__SetCommand_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<SetCommand_Request>);
    fn onrobot_rg_msgs__srv__SetCommand_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<SetCommand_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<SetCommand_Request>) -> bool;
}

// Corresponds to onrobot_rg_msgs__srv__SetCommand_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct SetCommand_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub command: rosidl_runtime_rs::String,

}



impl Default for SetCommand_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !onrobot_rg_msgs__srv__SetCommand_Request__init(&mut msg as *mut _) {
        panic!("Call to onrobot_rg_msgs__srv__SetCommand_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for SetCommand_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__srv__SetCommand_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__srv__SetCommand_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__srv__SetCommand_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for SetCommand_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for SetCommand_Request where Self: Sized {
  const TYPE_NAME: &'static str = "onrobot_rg_msgs/srv/SetCommand_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__onrobot_rg_msgs__srv__SetCommand_Request() }
  }
}


#[link(name = "onrobot_rg_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__onrobot_rg_msgs__srv__SetCommand_Response() -> *const std::ffi::c_void;
}

#[link(name = "onrobot_rg_msgs__rosidl_generator_c")]
extern "C" {
    fn onrobot_rg_msgs__srv__SetCommand_Response__init(msg: *mut SetCommand_Response) -> bool;
    fn onrobot_rg_msgs__srv__SetCommand_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<SetCommand_Response>, size: usize) -> bool;
    fn onrobot_rg_msgs__srv__SetCommand_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<SetCommand_Response>);
    fn onrobot_rg_msgs__srv__SetCommand_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<SetCommand_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<SetCommand_Response>) -> bool;
}

// Corresponds to onrobot_rg_msgs__srv__SetCommand_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct SetCommand_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub success: bool,


    // This member is not documented.
    #[allow(missing_docs)]
    pub message: rosidl_runtime_rs::String,

}



impl Default for SetCommand_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !onrobot_rg_msgs__srv__SetCommand_Response__init(&mut msg as *mut _) {
        panic!("Call to onrobot_rg_msgs__srv__SetCommand_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for SetCommand_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__srv__SetCommand_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__srv__SetCommand_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__srv__SetCommand_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for SetCommand_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for SetCommand_Response where Self: Sized {
  const TYPE_NAME: &'static str = "onrobot_rg_msgs/srv/SetCommand_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__onrobot_rg_msgs__srv__SetCommand_Response() }
  }
}


#[link(name = "onrobot_rg_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__onrobot_rg_msgs__srv__GripperPose_Request() -> *const std::ffi::c_void;
}

#[link(name = "onrobot_rg_msgs__rosidl_generator_c")]
extern "C" {
    fn onrobot_rg_msgs__srv__GripperPose_Request__init(msg: *mut GripperPose_Request) -> bool;
    fn onrobot_rg_msgs__srv__GripperPose_Request__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<GripperPose_Request>, size: usize) -> bool;
    fn onrobot_rg_msgs__srv__GripperPose_Request__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<GripperPose_Request>);
    fn onrobot_rg_msgs__srv__GripperPose_Request__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<GripperPose_Request>, out_seq: *mut rosidl_runtime_rs::Sequence<GripperPose_Request>) -> bool;
}

// Corresponds to onrobot_rg_msgs__srv__GripperPose_Request
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct GripperPose_Request {

    // This member is not documented.
    #[allow(missing_docs)]
    pub known: geometry_msgs::msg::rmw::Pose2D,

}



impl Default for GripperPose_Request {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !onrobot_rg_msgs__srv__GripperPose_Request__init(&mut msg as *mut _) {
        panic!("Call to onrobot_rg_msgs__srv__GripperPose_Request__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for GripperPose_Request {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__srv__GripperPose_Request__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__srv__GripperPose_Request__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__srv__GripperPose_Request__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for GripperPose_Request {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for GripperPose_Request where Self: Sized {
  const TYPE_NAME: &'static str = "onrobot_rg_msgs/srv/GripperPose_Request";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__onrobot_rg_msgs__srv__GripperPose_Request() }
  }
}


#[link(name = "onrobot_rg_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__onrobot_rg_msgs__srv__GripperPose_Response() -> *const std::ffi::c_void;
}

#[link(name = "onrobot_rg_msgs__rosidl_generator_c")]
extern "C" {
    fn onrobot_rg_msgs__srv__GripperPose_Response__init(msg: *mut GripperPose_Response) -> bool;
    fn onrobot_rg_msgs__srv__GripperPose_Response__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<GripperPose_Response>, size: usize) -> bool;
    fn onrobot_rg_msgs__srv__GripperPose_Response__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<GripperPose_Response>);
    fn onrobot_rg_msgs__srv__GripperPose_Response__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<GripperPose_Response>, out_seq: *mut rosidl_runtime_rs::Sequence<GripperPose_Response>) -> bool;
}

// Corresponds to onrobot_rg_msgs__srv__GripperPose_Response
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[allow(non_camel_case_types)]
#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct GripperPose_Response {

    // This member is not documented.
    #[allow(missing_docs)]
    pub pose: geometry_msgs::msg::rmw::Pose2D,

}



impl Default for GripperPose_Response {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !onrobot_rg_msgs__srv__GripperPose_Response__init(&mut msg as *mut _) {
        panic!("Call to onrobot_rg_msgs__srv__GripperPose_Response__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for GripperPose_Response {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__srv__GripperPose_Response__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__srv__GripperPose_Response__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__srv__GripperPose_Response__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for GripperPose_Response {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for GripperPose_Response where Self: Sized {
  const TYPE_NAME: &'static str = "onrobot_rg_msgs/srv/GripperPose_Response";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__onrobot_rg_msgs__srv__GripperPose_Response() }
  }
}






#[link(name = "onrobot_rg_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__onrobot_rg_msgs__srv__SetCommand() -> *const std::ffi::c_void;
}

// Corresponds to onrobot_rg_msgs__srv__SetCommand
#[allow(missing_docs, non_camel_case_types)]
pub struct SetCommand;

impl rosidl_runtime_rs::Service for SetCommand {
    type Request = SetCommand_Request;
    type Response = SetCommand_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__onrobot_rg_msgs__srv__SetCommand() }
    }
}




#[link(name = "onrobot_rg_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_service_type_support_handle__onrobot_rg_msgs__srv__GripperPose() -> *const std::ffi::c_void;
}

// Corresponds to onrobot_rg_msgs__srv__GripperPose
#[allow(missing_docs, non_camel_case_types)]
pub struct GripperPose;

impl rosidl_runtime_rs::Service for GripperPose {
    type Request = GripperPose_Request;
    type Response = GripperPose_Response;

    fn get_type_support() -> *const std::ffi::c_void {
        // SAFETY: No preconditions for this function.
        unsafe { rosidl_typesupport_c__get_service_type_support_handle__onrobot_rg_msgs__srv__GripperPose() }
    }
}


