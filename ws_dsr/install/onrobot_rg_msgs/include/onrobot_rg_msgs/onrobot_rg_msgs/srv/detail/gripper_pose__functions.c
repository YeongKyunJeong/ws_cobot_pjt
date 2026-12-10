// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from onrobot_rg_msgs:srv/GripperPose.idl
// generated code does not contain a copyright notice
#include "onrobot_rg_msgs/srv/detail/gripper_pose__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"

// Include directives for member types
// Member `known`
#include "geometry_msgs/msg/detail/pose2_d__functions.h"

bool
onrobot_rg_msgs__srv__GripperPose_Request__init(onrobot_rg_msgs__srv__GripperPose_Request * msg)
{
  if (!msg) {
    return false;
  }
  // known
  if (!geometry_msgs__msg__Pose2D__init(&msg->known)) {
    onrobot_rg_msgs__srv__GripperPose_Request__fini(msg);
    return false;
  }
  return true;
}

void
onrobot_rg_msgs__srv__GripperPose_Request__fini(onrobot_rg_msgs__srv__GripperPose_Request * msg)
{
  if (!msg) {
    return;
  }
  // known
  geometry_msgs__msg__Pose2D__fini(&msg->known);
}

bool
onrobot_rg_msgs__srv__GripperPose_Request__are_equal(const onrobot_rg_msgs__srv__GripperPose_Request * lhs, const onrobot_rg_msgs__srv__GripperPose_Request * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // known
  if (!geometry_msgs__msg__Pose2D__are_equal(
      &(lhs->known), &(rhs->known)))
  {
    return false;
  }
  return true;
}

bool
onrobot_rg_msgs__srv__GripperPose_Request__copy(
  const onrobot_rg_msgs__srv__GripperPose_Request * input,
  onrobot_rg_msgs__srv__GripperPose_Request * output)
{
  if (!input || !output) {
    return false;
  }
  // known
  if (!geometry_msgs__msg__Pose2D__copy(
      &(input->known), &(output->known)))
  {
    return false;
  }
  return true;
}

onrobot_rg_msgs__srv__GripperPose_Request *
onrobot_rg_msgs__srv__GripperPose_Request__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  onrobot_rg_msgs__srv__GripperPose_Request * msg = (onrobot_rg_msgs__srv__GripperPose_Request *)allocator.allocate(sizeof(onrobot_rg_msgs__srv__GripperPose_Request), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(onrobot_rg_msgs__srv__GripperPose_Request));
  bool success = onrobot_rg_msgs__srv__GripperPose_Request__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
onrobot_rg_msgs__srv__GripperPose_Request__destroy(onrobot_rg_msgs__srv__GripperPose_Request * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    onrobot_rg_msgs__srv__GripperPose_Request__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
onrobot_rg_msgs__srv__GripperPose_Request__Sequence__init(onrobot_rg_msgs__srv__GripperPose_Request__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  onrobot_rg_msgs__srv__GripperPose_Request * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(onrobot_rg_msgs__srv__GripperPose_Request)) {
      return false;
    }
    data = (onrobot_rg_msgs__srv__GripperPose_Request *)allocator.zero_allocate(size, sizeof(onrobot_rg_msgs__srv__GripperPose_Request), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = onrobot_rg_msgs__srv__GripperPose_Request__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        onrobot_rg_msgs__srv__GripperPose_Request__fini(&data[i - 1]);
      }
      allocator.deallocate(data, allocator.state);
      return false;
    }
  }
  array->data = data;
  array->size = size;
  array->capacity = size;
  return true;
}

void
onrobot_rg_msgs__srv__GripperPose_Request__Sequence__fini(onrobot_rg_msgs__srv__GripperPose_Request__Sequence * array)
{
  if (!array) {
    return;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();

  if (array->data) {
    // ensure that data and capacity values are consistent
    assert(array->capacity > 0);
    // finalize all array elements
    for (size_t i = 0; i < array->capacity; ++i) {
      onrobot_rg_msgs__srv__GripperPose_Request__fini(&array->data[i]);
    }
    allocator.deallocate(array->data, allocator.state);
    array->data = NULL;
    array->size = 0;
    array->capacity = 0;
  } else {
    // ensure that data, size, and capacity values are consistent
    assert(0 == array->size);
    assert(0 == array->capacity);
  }
}

onrobot_rg_msgs__srv__GripperPose_Request__Sequence *
onrobot_rg_msgs__srv__GripperPose_Request__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  onrobot_rg_msgs__srv__GripperPose_Request__Sequence * array = (onrobot_rg_msgs__srv__GripperPose_Request__Sequence *)allocator.allocate(sizeof(onrobot_rg_msgs__srv__GripperPose_Request__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = onrobot_rg_msgs__srv__GripperPose_Request__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
onrobot_rg_msgs__srv__GripperPose_Request__Sequence__destroy(onrobot_rg_msgs__srv__GripperPose_Request__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    onrobot_rg_msgs__srv__GripperPose_Request__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
onrobot_rg_msgs__srv__GripperPose_Request__Sequence__are_equal(const onrobot_rg_msgs__srv__GripperPose_Request__Sequence * lhs, const onrobot_rg_msgs__srv__GripperPose_Request__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!onrobot_rg_msgs__srv__GripperPose_Request__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
onrobot_rg_msgs__srv__GripperPose_Request__Sequence__copy(
  const onrobot_rg_msgs__srv__GripperPose_Request__Sequence * input,
  onrobot_rg_msgs__srv__GripperPose_Request__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(onrobot_rg_msgs__srv__GripperPose_Request)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(onrobot_rg_msgs__srv__GripperPose_Request);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    onrobot_rg_msgs__srv__GripperPose_Request * data =
      (onrobot_rg_msgs__srv__GripperPose_Request *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!onrobot_rg_msgs__srv__GripperPose_Request__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          onrobot_rg_msgs__srv__GripperPose_Request__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!onrobot_rg_msgs__srv__GripperPose_Request__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}


// Include directives for member types
// Member `pose`
// already included above
// #include "geometry_msgs/msg/detail/pose2_d__functions.h"

bool
onrobot_rg_msgs__srv__GripperPose_Response__init(onrobot_rg_msgs__srv__GripperPose_Response * msg)
{
  if (!msg) {
    return false;
  }
  // pose
  if (!geometry_msgs__msg__Pose2D__init(&msg->pose)) {
    onrobot_rg_msgs__srv__GripperPose_Response__fini(msg);
    return false;
  }
  return true;
}

void
onrobot_rg_msgs__srv__GripperPose_Response__fini(onrobot_rg_msgs__srv__GripperPose_Response * msg)
{
  if (!msg) {
    return;
  }
  // pose
  geometry_msgs__msg__Pose2D__fini(&msg->pose);
}

bool
onrobot_rg_msgs__srv__GripperPose_Response__are_equal(const onrobot_rg_msgs__srv__GripperPose_Response * lhs, const onrobot_rg_msgs__srv__GripperPose_Response * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // pose
  if (!geometry_msgs__msg__Pose2D__are_equal(
      &(lhs->pose), &(rhs->pose)))
  {
    return false;
  }
  return true;
}

bool
onrobot_rg_msgs__srv__GripperPose_Response__copy(
  const onrobot_rg_msgs__srv__GripperPose_Response * input,
  onrobot_rg_msgs__srv__GripperPose_Response * output)
{
  if (!input || !output) {
    return false;
  }
  // pose
  if (!geometry_msgs__msg__Pose2D__copy(
      &(input->pose), &(output->pose)))
  {
    return false;
  }
  return true;
}

onrobot_rg_msgs__srv__GripperPose_Response *
onrobot_rg_msgs__srv__GripperPose_Response__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  onrobot_rg_msgs__srv__GripperPose_Response * msg = (onrobot_rg_msgs__srv__GripperPose_Response *)allocator.allocate(sizeof(onrobot_rg_msgs__srv__GripperPose_Response), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(onrobot_rg_msgs__srv__GripperPose_Response));
  bool success = onrobot_rg_msgs__srv__GripperPose_Response__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
onrobot_rg_msgs__srv__GripperPose_Response__destroy(onrobot_rg_msgs__srv__GripperPose_Response * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    onrobot_rg_msgs__srv__GripperPose_Response__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
onrobot_rg_msgs__srv__GripperPose_Response__Sequence__init(onrobot_rg_msgs__srv__GripperPose_Response__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  onrobot_rg_msgs__srv__GripperPose_Response * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(onrobot_rg_msgs__srv__GripperPose_Response)) {
      return false;
    }
    data = (onrobot_rg_msgs__srv__GripperPose_Response *)allocator.zero_allocate(size, sizeof(onrobot_rg_msgs__srv__GripperPose_Response), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = onrobot_rg_msgs__srv__GripperPose_Response__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        onrobot_rg_msgs__srv__GripperPose_Response__fini(&data[i - 1]);
      }
      allocator.deallocate(data, allocator.state);
      return false;
    }
  }
  array->data = data;
  array->size = size;
  array->capacity = size;
  return true;
}

void
onrobot_rg_msgs__srv__GripperPose_Response__Sequence__fini(onrobot_rg_msgs__srv__GripperPose_Response__Sequence * array)
{
  if (!array) {
    return;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();

  if (array->data) {
    // ensure that data and capacity values are consistent
    assert(array->capacity > 0);
    // finalize all array elements
    for (size_t i = 0; i < array->capacity; ++i) {
      onrobot_rg_msgs__srv__GripperPose_Response__fini(&array->data[i]);
    }
    allocator.deallocate(array->data, allocator.state);
    array->data = NULL;
    array->size = 0;
    array->capacity = 0;
  } else {
    // ensure that data, size, and capacity values are consistent
    assert(0 == array->size);
    assert(0 == array->capacity);
  }
}

onrobot_rg_msgs__srv__GripperPose_Response__Sequence *
onrobot_rg_msgs__srv__GripperPose_Response__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  onrobot_rg_msgs__srv__GripperPose_Response__Sequence * array = (onrobot_rg_msgs__srv__GripperPose_Response__Sequence *)allocator.allocate(sizeof(onrobot_rg_msgs__srv__GripperPose_Response__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = onrobot_rg_msgs__srv__GripperPose_Response__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
onrobot_rg_msgs__srv__GripperPose_Response__Sequence__destroy(onrobot_rg_msgs__srv__GripperPose_Response__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    onrobot_rg_msgs__srv__GripperPose_Response__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
onrobot_rg_msgs__srv__GripperPose_Response__Sequence__are_equal(const onrobot_rg_msgs__srv__GripperPose_Response__Sequence * lhs, const onrobot_rg_msgs__srv__GripperPose_Response__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!onrobot_rg_msgs__srv__GripperPose_Response__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
onrobot_rg_msgs__srv__GripperPose_Response__Sequence__copy(
  const onrobot_rg_msgs__srv__GripperPose_Response__Sequence * input,
  onrobot_rg_msgs__srv__GripperPose_Response__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(onrobot_rg_msgs__srv__GripperPose_Response)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(onrobot_rg_msgs__srv__GripperPose_Response);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    onrobot_rg_msgs__srv__GripperPose_Response * data =
      (onrobot_rg_msgs__srv__GripperPose_Response *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!onrobot_rg_msgs__srv__GripperPose_Response__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          onrobot_rg_msgs__srv__GripperPose_Response__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!onrobot_rg_msgs__srv__GripperPose_Response__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}


// Include directives for member types
// Member `info`
#include "service_msgs/msg/detail/service_event_info__functions.h"
// Member `request`
// Member `response`
// already included above
// #include "onrobot_rg_msgs/srv/detail/gripper_pose__functions.h"

bool
onrobot_rg_msgs__srv__GripperPose_Event__init(onrobot_rg_msgs__srv__GripperPose_Event * msg)
{
  if (!msg) {
    return false;
  }
  // info
  if (!service_msgs__msg__ServiceEventInfo__init(&msg->info)) {
    onrobot_rg_msgs__srv__GripperPose_Event__fini(msg);
    return false;
  }
  // request
  if (!onrobot_rg_msgs__srv__GripperPose_Request__Sequence__init(&msg->request, 0)) {
    onrobot_rg_msgs__srv__GripperPose_Event__fini(msg);
    return false;
  }
  // response
  if (!onrobot_rg_msgs__srv__GripperPose_Response__Sequence__init(&msg->response, 0)) {
    onrobot_rg_msgs__srv__GripperPose_Event__fini(msg);
    return false;
  }
  return true;
}

void
onrobot_rg_msgs__srv__GripperPose_Event__fini(onrobot_rg_msgs__srv__GripperPose_Event * msg)
{
  if (!msg) {
    return;
  }
  // info
  service_msgs__msg__ServiceEventInfo__fini(&msg->info);
  // request
  onrobot_rg_msgs__srv__GripperPose_Request__Sequence__fini(&msg->request);
  // response
  onrobot_rg_msgs__srv__GripperPose_Response__Sequence__fini(&msg->response);
}

bool
onrobot_rg_msgs__srv__GripperPose_Event__are_equal(const onrobot_rg_msgs__srv__GripperPose_Event * lhs, const onrobot_rg_msgs__srv__GripperPose_Event * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // info
  if (!service_msgs__msg__ServiceEventInfo__are_equal(
      &(lhs->info), &(rhs->info)))
  {
    return false;
  }
  // request
  if (!onrobot_rg_msgs__srv__GripperPose_Request__Sequence__are_equal(
      &(lhs->request), &(rhs->request)))
  {
    return false;
  }
  // response
  if (!onrobot_rg_msgs__srv__GripperPose_Response__Sequence__are_equal(
      &(lhs->response), &(rhs->response)))
  {
    return false;
  }
  return true;
}

bool
onrobot_rg_msgs__srv__GripperPose_Event__copy(
  const onrobot_rg_msgs__srv__GripperPose_Event * input,
  onrobot_rg_msgs__srv__GripperPose_Event * output)
{
  if (!input || !output) {
    return false;
  }
  // info
  if (!service_msgs__msg__ServiceEventInfo__copy(
      &(input->info), &(output->info)))
  {
    return false;
  }
  // request
  if (!onrobot_rg_msgs__srv__GripperPose_Request__Sequence__copy(
      &(input->request), &(output->request)))
  {
    return false;
  }
  // response
  if (!onrobot_rg_msgs__srv__GripperPose_Response__Sequence__copy(
      &(input->response), &(output->response)))
  {
    return false;
  }
  return true;
}

onrobot_rg_msgs__srv__GripperPose_Event *
onrobot_rg_msgs__srv__GripperPose_Event__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  onrobot_rg_msgs__srv__GripperPose_Event * msg = (onrobot_rg_msgs__srv__GripperPose_Event *)allocator.allocate(sizeof(onrobot_rg_msgs__srv__GripperPose_Event), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(onrobot_rg_msgs__srv__GripperPose_Event));
  bool success = onrobot_rg_msgs__srv__GripperPose_Event__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
onrobot_rg_msgs__srv__GripperPose_Event__destroy(onrobot_rg_msgs__srv__GripperPose_Event * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    onrobot_rg_msgs__srv__GripperPose_Event__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
onrobot_rg_msgs__srv__GripperPose_Event__Sequence__init(onrobot_rg_msgs__srv__GripperPose_Event__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  onrobot_rg_msgs__srv__GripperPose_Event * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(onrobot_rg_msgs__srv__GripperPose_Event)) {
      return false;
    }
    data = (onrobot_rg_msgs__srv__GripperPose_Event *)allocator.zero_allocate(size, sizeof(onrobot_rg_msgs__srv__GripperPose_Event), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = onrobot_rg_msgs__srv__GripperPose_Event__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        onrobot_rg_msgs__srv__GripperPose_Event__fini(&data[i - 1]);
      }
      allocator.deallocate(data, allocator.state);
      return false;
    }
  }
  array->data = data;
  array->size = size;
  array->capacity = size;
  return true;
}

void
onrobot_rg_msgs__srv__GripperPose_Event__Sequence__fini(onrobot_rg_msgs__srv__GripperPose_Event__Sequence * array)
{
  if (!array) {
    return;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();

  if (array->data) {
    // ensure that data and capacity values are consistent
    assert(array->capacity > 0);
    // finalize all array elements
    for (size_t i = 0; i < array->capacity; ++i) {
      onrobot_rg_msgs__srv__GripperPose_Event__fini(&array->data[i]);
    }
    allocator.deallocate(array->data, allocator.state);
    array->data = NULL;
    array->size = 0;
    array->capacity = 0;
  } else {
    // ensure that data, size, and capacity values are consistent
    assert(0 == array->size);
    assert(0 == array->capacity);
  }
}

onrobot_rg_msgs__srv__GripperPose_Event__Sequence *
onrobot_rg_msgs__srv__GripperPose_Event__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  onrobot_rg_msgs__srv__GripperPose_Event__Sequence * array = (onrobot_rg_msgs__srv__GripperPose_Event__Sequence *)allocator.allocate(sizeof(onrobot_rg_msgs__srv__GripperPose_Event__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = onrobot_rg_msgs__srv__GripperPose_Event__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
onrobot_rg_msgs__srv__GripperPose_Event__Sequence__destroy(onrobot_rg_msgs__srv__GripperPose_Event__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    onrobot_rg_msgs__srv__GripperPose_Event__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
onrobot_rg_msgs__srv__GripperPose_Event__Sequence__are_equal(const onrobot_rg_msgs__srv__GripperPose_Event__Sequence * lhs, const onrobot_rg_msgs__srv__GripperPose_Event__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!onrobot_rg_msgs__srv__GripperPose_Event__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
onrobot_rg_msgs__srv__GripperPose_Event__Sequence__copy(
  const onrobot_rg_msgs__srv__GripperPose_Event__Sequence * input,
  onrobot_rg_msgs__srv__GripperPose_Event__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(onrobot_rg_msgs__srv__GripperPose_Event)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(onrobot_rg_msgs__srv__GripperPose_Event);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    onrobot_rg_msgs__srv__GripperPose_Event * data =
      (onrobot_rg_msgs__srv__GripperPose_Event *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!onrobot_rg_msgs__srv__GripperPose_Event__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          onrobot_rg_msgs__srv__GripperPose_Event__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!onrobot_rg_msgs__srv__GripperPose_Event__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
