#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};



// Corresponds to onrobot_rg_msgs__msg__OnRobotRGInput
/// gfof : Current fingertip offset in 1/10 millimeters. The value is a signed two's complement number.

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::OnRobotRGInput::default())
  }
}

impl rosidl_runtime_rs::Message for OnRobotRGInput {
  type RmwMsg = super::msg::rmw::OnRobotRGInput;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        gfof: msg.gfof,
        ggwd: msg.ggwd,
        gsta: msg.gsta,
        gwdf: msg.gwdf,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      gfof: msg.gfof,
      ggwd: msg.ggwd,
      gsta: msg.gsta,
      gwdf: msg.gwdf,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      gfof: msg.gfof,
      ggwd: msg.ggwd,
      gsta: msg.gsta,
      gwdf: msg.gwdf,
    }
  }
}


// Corresponds to onrobot_rg_msgs__msg__OnRobotRGOutput
/// rgfr : The target force to be reached when gripping and holding a workpiece.
///        It must be provided in 1/10th Newtons.
///        The valid range is 0 to 400 for the RG2 and 0 to 1200 for the RG6.

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::OnRobotRGOutput::default())
  }
}

impl rosidl_runtime_rs::Message for OnRobotRGOutput {
  type RmwMsg = super::msg::rmw::OnRobotRGOutput;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        rgfr: msg.rgfr,
        rgwd: msg.rgwd,
        rctr: msg.rctr,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      rgfr: msg.rgfr,
      rgwd: msg.rgwd,
      rctr: msg.rctr,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      rgfr: msg.rgfr,
      rgwd: msg.rgwd,
      rctr: msg.rctr,
    }
  }
}


