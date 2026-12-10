// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from dsr_msgs2:srv/MoveSpiral.idl
// generated code does not contain a copyright notice
#include "dsr_msgs2/srv/detail/move_spiral__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"

bool
dsr_msgs2__srv__MoveSpiral_Request__init(dsr_msgs2__srv__MoveSpiral_Request * msg)
{
  if (!msg) {
    return false;
  }
  // revolution
  // max_radius
  // max_length
  // target_pos
  // vel
  // acc
  // time
  // task_axis
  // ref
  // mode
  // spiral_dir
  // rot_dir
  // sync_type
  return true;
}

void
dsr_msgs2__srv__MoveSpiral_Request__fini(dsr_msgs2__srv__MoveSpiral_Request * msg)
{
  if (!msg) {
    return;
  }
  // revolution
  // max_radius
  // max_length
  // target_pos
  // vel
  // acc
  // time
  // task_axis
  // ref
  // mode
  // spiral_dir
  // rot_dir
  // sync_type
}

bool
dsr_msgs2__srv__MoveSpiral_Request__are_equal(const dsr_msgs2__srv__MoveSpiral_Request * lhs, const dsr_msgs2__srv__MoveSpiral_Request * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // revolution
  if (lhs->revolution != rhs->revolution) {
    return false;
  }
  // max_radius
  if (lhs->max_radius != rhs->max_radius) {
    return false;
  }
  // max_length
  if (lhs->max_length != rhs->max_length) {
    return false;
  }
  // target_pos
  for (size_t i = 0; i < 3; ++i) {
    if (lhs->target_pos[i] != rhs->target_pos[i]) {
      return false;
    }
  }
  // vel
  for (size_t i = 0; i < 2; ++i) {
    if (lhs->vel[i] != rhs->vel[i]) {
      return false;
    }
  }
  // acc
  for (size_t i = 0; i < 2; ++i) {
    if (lhs->acc[i] != rhs->acc[i]) {
      return false;
    }
  }
  // time
  if (lhs->time != rhs->time) {
    return false;
  }
  // task_axis
  if (lhs->task_axis != rhs->task_axis) {
    return false;
  }
  // ref
  if (lhs->ref != rhs->ref) {
    return false;
  }
  // mode
  if (lhs->mode != rhs->mode) {
    return false;
  }
  // spiral_dir
  if (lhs->spiral_dir != rhs->spiral_dir) {
    return false;
  }
  // rot_dir
  if (lhs->rot_dir != rhs->rot_dir) {
    return false;
  }
  // sync_type
  if (lhs->sync_type != rhs->sync_type) {
    return false;
  }
  return true;
}

bool
dsr_msgs2__srv__MoveSpiral_Request__copy(
  const dsr_msgs2__srv__MoveSpiral_Request * input,
  dsr_msgs2__srv__MoveSpiral_Request * output)
{
  if (!input || !output) {
    return false;
  }
  // revolution
  output->revolution = input->revolution;
  // max_radius
  output->max_radius = input->max_radius;
  // max_length
  output->max_length = input->max_length;
  // target_pos
  for (size_t i = 0; i < 3; ++i) {
    output->target_pos[i] = input->target_pos[i];
  }
  // vel
  for (size_t i = 0; i < 2; ++i) {
    output->vel[i] = input->vel[i];
  }
  // acc
  for (size_t i = 0; i < 2; ++i) {
    output->acc[i] = input->acc[i];
  }
  // time
  output->time = input->time;
  // task_axis
  output->task_axis = input->task_axis;
  // ref
  output->ref = input->ref;
  // mode
  output->mode = input->mode;
  // spiral_dir
  output->spiral_dir = input->spiral_dir;
  // rot_dir
  output->rot_dir = input->rot_dir;
  // sync_type
  output->sync_type = input->sync_type;
  return true;
}

dsr_msgs2__srv__MoveSpiral_Request *
dsr_msgs2__srv__MoveSpiral_Request__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__MoveSpiral_Request * msg = (dsr_msgs2__srv__MoveSpiral_Request *)allocator.allocate(sizeof(dsr_msgs2__srv__MoveSpiral_Request), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(dsr_msgs2__srv__MoveSpiral_Request));
  bool success = dsr_msgs2__srv__MoveSpiral_Request__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
dsr_msgs2__srv__MoveSpiral_Request__destroy(dsr_msgs2__srv__MoveSpiral_Request * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    dsr_msgs2__srv__MoveSpiral_Request__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
dsr_msgs2__srv__MoveSpiral_Request__Sequence__init(dsr_msgs2__srv__MoveSpiral_Request__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__MoveSpiral_Request * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(dsr_msgs2__srv__MoveSpiral_Request)) {
      return false;
    }
    data = (dsr_msgs2__srv__MoveSpiral_Request *)allocator.zero_allocate(size, sizeof(dsr_msgs2__srv__MoveSpiral_Request), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = dsr_msgs2__srv__MoveSpiral_Request__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        dsr_msgs2__srv__MoveSpiral_Request__fini(&data[i - 1]);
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
dsr_msgs2__srv__MoveSpiral_Request__Sequence__fini(dsr_msgs2__srv__MoveSpiral_Request__Sequence * array)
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
      dsr_msgs2__srv__MoveSpiral_Request__fini(&array->data[i]);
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

dsr_msgs2__srv__MoveSpiral_Request__Sequence *
dsr_msgs2__srv__MoveSpiral_Request__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__MoveSpiral_Request__Sequence * array = (dsr_msgs2__srv__MoveSpiral_Request__Sequence *)allocator.allocate(sizeof(dsr_msgs2__srv__MoveSpiral_Request__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = dsr_msgs2__srv__MoveSpiral_Request__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
dsr_msgs2__srv__MoveSpiral_Request__Sequence__destroy(dsr_msgs2__srv__MoveSpiral_Request__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    dsr_msgs2__srv__MoveSpiral_Request__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
dsr_msgs2__srv__MoveSpiral_Request__Sequence__are_equal(const dsr_msgs2__srv__MoveSpiral_Request__Sequence * lhs, const dsr_msgs2__srv__MoveSpiral_Request__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!dsr_msgs2__srv__MoveSpiral_Request__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
dsr_msgs2__srv__MoveSpiral_Request__Sequence__copy(
  const dsr_msgs2__srv__MoveSpiral_Request__Sequence * input,
  dsr_msgs2__srv__MoveSpiral_Request__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(dsr_msgs2__srv__MoveSpiral_Request)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(dsr_msgs2__srv__MoveSpiral_Request);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    dsr_msgs2__srv__MoveSpiral_Request * data =
      (dsr_msgs2__srv__MoveSpiral_Request *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!dsr_msgs2__srv__MoveSpiral_Request__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          dsr_msgs2__srv__MoveSpiral_Request__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!dsr_msgs2__srv__MoveSpiral_Request__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}


bool
dsr_msgs2__srv__MoveSpiral_Response__init(dsr_msgs2__srv__MoveSpiral_Response * msg)
{
  if (!msg) {
    return false;
  }
  // success
  return true;
}

void
dsr_msgs2__srv__MoveSpiral_Response__fini(dsr_msgs2__srv__MoveSpiral_Response * msg)
{
  if (!msg) {
    return;
  }
  // success
}

bool
dsr_msgs2__srv__MoveSpiral_Response__are_equal(const dsr_msgs2__srv__MoveSpiral_Response * lhs, const dsr_msgs2__srv__MoveSpiral_Response * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // success
  if (lhs->success != rhs->success) {
    return false;
  }
  return true;
}

bool
dsr_msgs2__srv__MoveSpiral_Response__copy(
  const dsr_msgs2__srv__MoveSpiral_Response * input,
  dsr_msgs2__srv__MoveSpiral_Response * output)
{
  if (!input || !output) {
    return false;
  }
  // success
  output->success = input->success;
  return true;
}

dsr_msgs2__srv__MoveSpiral_Response *
dsr_msgs2__srv__MoveSpiral_Response__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__MoveSpiral_Response * msg = (dsr_msgs2__srv__MoveSpiral_Response *)allocator.allocate(sizeof(dsr_msgs2__srv__MoveSpiral_Response), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(dsr_msgs2__srv__MoveSpiral_Response));
  bool success = dsr_msgs2__srv__MoveSpiral_Response__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
dsr_msgs2__srv__MoveSpiral_Response__destroy(dsr_msgs2__srv__MoveSpiral_Response * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    dsr_msgs2__srv__MoveSpiral_Response__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
dsr_msgs2__srv__MoveSpiral_Response__Sequence__init(dsr_msgs2__srv__MoveSpiral_Response__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__MoveSpiral_Response * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(dsr_msgs2__srv__MoveSpiral_Response)) {
      return false;
    }
    data = (dsr_msgs2__srv__MoveSpiral_Response *)allocator.zero_allocate(size, sizeof(dsr_msgs2__srv__MoveSpiral_Response), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = dsr_msgs2__srv__MoveSpiral_Response__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        dsr_msgs2__srv__MoveSpiral_Response__fini(&data[i - 1]);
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
dsr_msgs2__srv__MoveSpiral_Response__Sequence__fini(dsr_msgs2__srv__MoveSpiral_Response__Sequence * array)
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
      dsr_msgs2__srv__MoveSpiral_Response__fini(&array->data[i]);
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

dsr_msgs2__srv__MoveSpiral_Response__Sequence *
dsr_msgs2__srv__MoveSpiral_Response__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__MoveSpiral_Response__Sequence * array = (dsr_msgs2__srv__MoveSpiral_Response__Sequence *)allocator.allocate(sizeof(dsr_msgs2__srv__MoveSpiral_Response__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = dsr_msgs2__srv__MoveSpiral_Response__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
dsr_msgs2__srv__MoveSpiral_Response__Sequence__destroy(dsr_msgs2__srv__MoveSpiral_Response__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    dsr_msgs2__srv__MoveSpiral_Response__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
dsr_msgs2__srv__MoveSpiral_Response__Sequence__are_equal(const dsr_msgs2__srv__MoveSpiral_Response__Sequence * lhs, const dsr_msgs2__srv__MoveSpiral_Response__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!dsr_msgs2__srv__MoveSpiral_Response__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
dsr_msgs2__srv__MoveSpiral_Response__Sequence__copy(
  const dsr_msgs2__srv__MoveSpiral_Response__Sequence * input,
  dsr_msgs2__srv__MoveSpiral_Response__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(dsr_msgs2__srv__MoveSpiral_Response)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(dsr_msgs2__srv__MoveSpiral_Response);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    dsr_msgs2__srv__MoveSpiral_Response * data =
      (dsr_msgs2__srv__MoveSpiral_Response *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!dsr_msgs2__srv__MoveSpiral_Response__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          dsr_msgs2__srv__MoveSpiral_Response__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!dsr_msgs2__srv__MoveSpiral_Response__copy(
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
// #include "dsr_msgs2/srv/detail/move_spiral__functions.h"

bool
dsr_msgs2__srv__MoveSpiral_Event__init(dsr_msgs2__srv__MoveSpiral_Event * msg)
{
  if (!msg) {
    return false;
  }
  // info
  if (!service_msgs__msg__ServiceEventInfo__init(&msg->info)) {
    dsr_msgs2__srv__MoveSpiral_Event__fini(msg);
    return false;
  }
  // request
  if (!dsr_msgs2__srv__MoveSpiral_Request__Sequence__init(&msg->request, 0)) {
    dsr_msgs2__srv__MoveSpiral_Event__fini(msg);
    return false;
  }
  // response
  if (!dsr_msgs2__srv__MoveSpiral_Response__Sequence__init(&msg->response, 0)) {
    dsr_msgs2__srv__MoveSpiral_Event__fini(msg);
    return false;
  }
  return true;
}

void
dsr_msgs2__srv__MoveSpiral_Event__fini(dsr_msgs2__srv__MoveSpiral_Event * msg)
{
  if (!msg) {
    return;
  }
  // info
  service_msgs__msg__ServiceEventInfo__fini(&msg->info);
  // request
  dsr_msgs2__srv__MoveSpiral_Request__Sequence__fini(&msg->request);
  // response
  dsr_msgs2__srv__MoveSpiral_Response__Sequence__fini(&msg->response);
}

bool
dsr_msgs2__srv__MoveSpiral_Event__are_equal(const dsr_msgs2__srv__MoveSpiral_Event * lhs, const dsr_msgs2__srv__MoveSpiral_Event * rhs)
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
  if (!dsr_msgs2__srv__MoveSpiral_Request__Sequence__are_equal(
      &(lhs->request), &(rhs->request)))
  {
    return false;
  }
  // response
  if (!dsr_msgs2__srv__MoveSpiral_Response__Sequence__are_equal(
      &(lhs->response), &(rhs->response)))
  {
    return false;
  }
  return true;
}

bool
dsr_msgs2__srv__MoveSpiral_Event__copy(
  const dsr_msgs2__srv__MoveSpiral_Event * input,
  dsr_msgs2__srv__MoveSpiral_Event * output)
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
  if (!dsr_msgs2__srv__MoveSpiral_Request__Sequence__copy(
      &(input->request), &(output->request)))
  {
    return false;
  }
  // response
  if (!dsr_msgs2__srv__MoveSpiral_Response__Sequence__copy(
      &(input->response), &(output->response)))
  {
    return false;
  }
  return true;
}

dsr_msgs2__srv__MoveSpiral_Event *
dsr_msgs2__srv__MoveSpiral_Event__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__MoveSpiral_Event * msg = (dsr_msgs2__srv__MoveSpiral_Event *)allocator.allocate(sizeof(dsr_msgs2__srv__MoveSpiral_Event), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(dsr_msgs2__srv__MoveSpiral_Event));
  bool success = dsr_msgs2__srv__MoveSpiral_Event__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
dsr_msgs2__srv__MoveSpiral_Event__destroy(dsr_msgs2__srv__MoveSpiral_Event * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    dsr_msgs2__srv__MoveSpiral_Event__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
dsr_msgs2__srv__MoveSpiral_Event__Sequence__init(dsr_msgs2__srv__MoveSpiral_Event__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__MoveSpiral_Event * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(dsr_msgs2__srv__MoveSpiral_Event)) {
      return false;
    }
    data = (dsr_msgs2__srv__MoveSpiral_Event *)allocator.zero_allocate(size, sizeof(dsr_msgs2__srv__MoveSpiral_Event), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = dsr_msgs2__srv__MoveSpiral_Event__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        dsr_msgs2__srv__MoveSpiral_Event__fini(&data[i - 1]);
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
dsr_msgs2__srv__MoveSpiral_Event__Sequence__fini(dsr_msgs2__srv__MoveSpiral_Event__Sequence * array)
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
      dsr_msgs2__srv__MoveSpiral_Event__fini(&array->data[i]);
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

dsr_msgs2__srv__MoveSpiral_Event__Sequence *
dsr_msgs2__srv__MoveSpiral_Event__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__MoveSpiral_Event__Sequence * array = (dsr_msgs2__srv__MoveSpiral_Event__Sequence *)allocator.allocate(sizeof(dsr_msgs2__srv__MoveSpiral_Event__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = dsr_msgs2__srv__MoveSpiral_Event__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
dsr_msgs2__srv__MoveSpiral_Event__Sequence__destroy(dsr_msgs2__srv__MoveSpiral_Event__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    dsr_msgs2__srv__MoveSpiral_Event__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
dsr_msgs2__srv__MoveSpiral_Event__Sequence__are_equal(const dsr_msgs2__srv__MoveSpiral_Event__Sequence * lhs, const dsr_msgs2__srv__MoveSpiral_Event__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!dsr_msgs2__srv__MoveSpiral_Event__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
dsr_msgs2__srv__MoveSpiral_Event__Sequence__copy(
  const dsr_msgs2__srv__MoveSpiral_Event__Sequence * input,
  dsr_msgs2__srv__MoveSpiral_Event__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(dsr_msgs2__srv__MoveSpiral_Event)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(dsr_msgs2__srv__MoveSpiral_Event);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    dsr_msgs2__srv__MoveSpiral_Event * data =
      (dsr_msgs2__srv__MoveSpiral_Event *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!dsr_msgs2__srv__MoveSpiral_Event__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          dsr_msgs2__srv__MoveSpiral_Event__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!dsr_msgs2__srv__MoveSpiral_Event__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
