#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};


#[link(name = "onrobot_rg_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__onrobot_rg_msgs__msg__OnRobotRGInput() -> *const std::ffi::c_void;
}

#[link(name = "onrobot_rg_msgs__rosidl_generator_c")]
extern "C" {
    fn onrobot_rg_msgs__msg__OnRobotRGInput__init(msg: *mut OnRobotRGInput) -> bool;
    fn onrobot_rg_msgs__msg__OnRobotRGInput__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<OnRobotRGInput>, size: usize) -> bool;
    fn onrobot_rg_msgs__msg__OnRobotRGInput__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<OnRobotRGInput>);
    fn onrobot_rg_msgs__msg__OnRobotRGInput__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<OnRobotRGInput>, out_seq: *mut rosidl_runtime_rs::Sequence<OnRobotRGInput>) -> bool;
}

// Corresponds to onrobot_rg_msgs__msg__OnRobotRGInput
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]

/// gfof : Current fingertip offset in 1/10 millimeters. The value is a signed two's complement number.

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct OnRobotRGInput {

    // This member is not documented.
    #[allow(missing_docs)]
    pub gfof: u16,

    /// ggwd : Current width between the gripper fingers in 1/10 millimeters.
    ///        The width is provided without any fingertip offset, as it is measured between the insides of the aluminum fingers.
    pub ggwd: u16,

    /// gsta : Current device status, which indicates the status of the gripper and its motion.
    /// Bit       - Name              - Description
    /// 0 (LSB)   - Busy              - High (1) when a motion is ongoing, low (0) when not. The gripper will only accept new commands when this flag is low.
    /// 1         - Grip detected     - High (1) when an internal- or external grip is detected.
    /// 2         - S1 pushed         - High (1) when safety switch 1 is pushed.
    /// 3         - S1 trigged        - High (1) when safety circuit 1 is activated. The gripper will not move while this flag is high.
    /// 4         - S2 pushed         - High (1) when safety switch 2 is pushed.
    /// 5         - S2 trigged        - High (1) when safety circuit 2 is activated. The gripper will not move while this flag is high.
    /// 6         - Safety error      - High (1) when on power on any of the safety switch is pushed.
    /// 7 - 15    - Reserved          - Not used.
    pub gsta: u8,

    /// gwdf : Current width between the gripper fingers in 1/10 millimeters.
    ///        The set fingertip offset is considered.
    pub gwdf: u16,

}



impl Default for OnRobotRGInput {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !onrobot_rg_msgs__msg__OnRobotRGInput__init(&mut msg as *mut _) {
        panic!("Call to onrobot_rg_msgs__msg__OnRobotRGInput__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for OnRobotRGInput {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__msg__OnRobotRGInput__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__msg__OnRobotRGInput__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__msg__OnRobotRGInput__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for OnRobotRGInput {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for OnRobotRGInput where Self: Sized {
  const TYPE_NAME: &'static str = "onrobot_rg_msgs/msg/OnRobotRGInput";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__onrobot_rg_msgs__msg__OnRobotRGInput() }
  }
}


#[link(name = "onrobot_rg_msgs__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__onrobot_rg_msgs__msg__OnRobotRGOutput() -> *const std::ffi::c_void;
}

#[link(name = "onrobot_rg_msgs__rosidl_generator_c")]
extern "C" {
    fn onrobot_rg_msgs__msg__OnRobotRGOutput__init(msg: *mut OnRobotRGOutput) -> bool;
    fn onrobot_rg_msgs__msg__OnRobotRGOutput__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<OnRobotRGOutput>, size: usize) -> bool;
    fn onrobot_rg_msgs__msg__OnRobotRGOutput__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<OnRobotRGOutput>);
    fn onrobot_rg_msgs__msg__OnRobotRGOutput__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<OnRobotRGOutput>, out_seq: *mut rosidl_runtime_rs::Sequence<OnRobotRGOutput>) -> bool;
}

// Corresponds to onrobot_rg_msgs__msg__OnRobotRGOutput
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]

/// rgfr : The target force to be reached when gripping and holding a workpiece.
///        It must be provided in 1/10th Newtons.
///        The valid range is 0 to 400 for the RG2 and 0 to 1200 for the RG6.

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct OnRobotRGOutput {

    // This member is not documented.
    #[allow(missing_docs)]
    pub rgfr: u16,

    /// rgwd : The target width between the finger to be moved to and maintained.
    ///        It must be provided in 1/10th millimeters.
    ///        The valid range is 0 to 1100 for the RG2 and 0 to 1600 for the RG6.
    ///        Please note that the target width should be provided corrected for any fingertip offset,
    ///        as it is measured between the insides of the aluminum fingers.
    pub rgwd: u16,

    /// rctr : The control field is used to start and stop gripper motion.
    ///        Only one option should be set at a time.
    ///        Please note that the gripper will not start a new motion
    ///        before the one currently being executed is done (see busy flag in the Status field).
    /// 0x0001 - grip
    ///          Start the motion, with the preset target force and width.
    ///          Width is calculated without the fingertip offset.
    ///          Please note that the gripper will ignore this command
    ///          if the busy flag is set in the status field.
    /// 0x0008 - stop
    ///          Stop the current motion.
    /// 0x0010 - grip_w_offset
    ///          Same as grip, but width is calculated with the set fingertip offset.
    pub rctr: u8,

}



impl Default for OnRobotRGOutput {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !onrobot_rg_msgs__msg__OnRobotRGOutput__init(&mut msg as *mut _) {
        panic!("Call to onrobot_rg_msgs__msg__OnRobotRGOutput__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for OnRobotRGOutput {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__msg__OnRobotRGOutput__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__msg__OnRobotRGOutput__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { onrobot_rg_msgs__msg__OnRobotRGOutput__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for OnRobotRGOutput {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for OnRobotRGOutput where Self: Sized {
  const TYPE_NAME: &'static str = "onrobot_rg_msgs/msg/OnRobotRGOutput";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__onrobot_rg_msgs__msg__OnRobotRGOutput() }
  }
}


