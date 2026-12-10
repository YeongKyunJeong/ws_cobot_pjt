// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from dsr_msgs2:srv/ConfigCreateTool.idl
// generated code does not contain a copyright notice
#include "dsr_msgs2/srv/detail/config_create_tool__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"

// Include directives for member types
// Member `name`
#include "rosidl_runtime_c/string_functions.h"

bool
dsr_msgs2__srv__ConfigCreateTool_Request__init(dsr_msgs2__srv__ConfigCreateTool_Request * msg)
{
  if (!msg) {
    return false;
  }
  // name
  if (!rosidl_runtime_c__String__init(&msg->name)) {
    dsr_msgs2__srv__ConfigCreateTool_Request__fini(msg);
    return false;
  }
  // weight
  // cog
  // inertia
  return true;
}

void
dsr_msgs2__srv__ConfigCreateTool_Request__fini(dsr_msgs2__srv__ConfigCreateTool_Request * msg)
{
  if (!msg) {
    return;
  }
  // name
  rosidl_runtime_c__String__fini(&msg->name);
  // weight
  // cog
  // inertia
}

bool
dsr_msgs2__srv__ConfigCreateTool_Request__are_equal(const dsr_msgs2__srv__ConfigCreateTool_Request * lhs, const dsr_msgs2__srv__ConfigCreateTool_Request * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // name
  if (!rosidl_runtime_c__String__are_equal(
      &(lhs->name), &(rhs->name)))
  {
    return false;
  }
  // weight
  if (lhs->weight != rhs->weight) {
    return false;
  }
  // cog
  for (size_t i = 0; i < 3; ++i) {
    if (lhs->cog[i] != rhs->cog[i]) {
      return false;
    }
  }
  // inertia
  for (size_t i = 0; i < 6; ++i) {
    if (lhs->inertia[i] != rhs->inertia[i]) {
      return false;
    }
  }
  return true;
}

bool
dsr_msgs2__srv__ConfigCreateTool_Request__copy(
  const dsr_msgs2__srv__ConfigCreateTool_Request * input,
  dsr_msgs2__srv__ConfigCreateTool_Request * output)
{
  if (!input || !output) {
    return false;
  }
  // name
  if (!rosidl_runtime_c__String__copy(
      &(input->name), &(output->name)))
  {
    return false;
  }
  // weight
  output->weight = input->weight;
  // cog
  for (size_t i = 0; i < 3; ++i) {
    output->cog[i] = input->cog[i];
  }
  // inertia
  for (size_t i = 0; i < 6; ++i) {
    output->inertia[i] = input->inertia[i];
  }
  return true;
}

dsr_msgs2__srv__ConfigCreateTool_Request *
dsr_msgs2__srv__ConfigCreateTool_Request__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__ConfigCreateTool_Request * msg = (dsr_msgs2__srv__ConfigCreateTool_Request *)allocator.allocate(sizeof(dsr_msgs2__srv__ConfigCreateTool_Request), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(dsr_msgs2__srv__ConfigCreateTool_Request));
  bool success = dsr_msgs2__srv__ConfigCreateTool_Request__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
dsr_msgs2__srv__ConfigCreateTool_Request__destroy(dsr_msgs2__srv__ConfigCreateTool_Request * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    dsr_msgs2__srv__ConfigCreateTool_Request__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
dsr_msgs2__srv__ConfigCreateTool_Request__Sequence__init(dsr_msgs2__srv__ConfigCreateTool_Request__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__ConfigCreateTool_Request * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(dsr_msgs2__srv__ConfigCreateTool_Request)) {
      return false;
    }
    data = (dsr_msgs2__srv__ConfigCreateTool_Request *)allocator.zero_allocate(size, sizeof(dsr_msgs2__srv__ConfigCreateTool_Request), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = dsr_msgs2__srv__ConfigCreateTool_Request__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        dsr_msgs2__srv__ConfigCreateTool_Request__fini(&data[i - 1]);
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
dsr_msgs2__srv__ConfigCreateTool_Request__Sequence__fini(dsr_msgs2__srv__ConfigCreateTool_Request__Sequence * array)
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
      dsr_msgs2__srv__ConfigCreateTool_Request__fini(&array->data[i]);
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

dsr_msgs2__srv__ConfigCreateTool_Request__Sequence *
dsr_msgs2__srv__ConfigCreateTool_Request__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__ConfigCreateTool_Request__Sequence * array = (dsr_msgs2__srv__ConfigCreateTool_Request__Sequence *)allocator.allocate(sizeof(dsr_msgs2__srv__ConfigCreateTool_Request__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = dsr_msgs2__srv__ConfigCreateTool_Request__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
dsr_msgs2__srv__ConfigCreateTool_Request__Sequence__destroy(dsr_msgs2__srv__ConfigCreateTool_Request__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    dsr_msgs2__srv__ConfigCreateTool_Request__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
dsr_msgs2__srv__ConfigCreateTool_Request__Sequence__are_equal(const dsr_msgs2__srv__ConfigCreateTool_Request__Sequence * lhs, const dsr_msgs2__srv__ConfigCreateTool_Request__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!dsr_msgs2__srv__ConfigCreateTool_Request__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
dsr_msgs2__srv__ConfigCreateTool_Request__Sequence__copy(
  const dsr_msgs2__srv__ConfigCreateTool_Request__Sequence * input,
  dsr_msgs2__srv__ConfigCreateTool_Request__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(dsr_msgs2__srv__ConfigCreateTool_Request)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(dsr_msgs2__srv__ConfigCreateTool_Request);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    dsr_msgs2__srv__ConfigCreateTool_Request * data =
      (dsr_msgs2__srv__ConfigCreateTool_Request *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!dsr_msgs2__srv__ConfigCreateTool_Request__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          dsr_msgs2__srv__ConfigCreateTool_Request__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!dsr_msgs2__srv__ConfigCreateTool_Request__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}


bool
dsr_msgs2__srv__ConfigCreateTool_Response__init(dsr_msgs2__srv__ConfigCreateTool_Response * msg)
{
  if (!msg) {
    return false;
  }
  // success
  return true;
}

void
dsr_msgs2__srv__ConfigCreateTool_Response__fini(dsr_msgs2__srv__ConfigCreateTool_Response * msg)
{
  if (!msg) {
    return;
  }
  // success
}

bool
dsr_msgs2__srv__ConfigCreateTool_Response__are_equal(const dsr_msgs2__srv__ConfigCreateTool_Response * lhs, const dsr_msgs2__srv__ConfigCreateTool_Response * rhs)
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
dsr_msgs2__srv__ConfigCreateTool_Response__copy(
  const dsr_msgs2__srv__ConfigCreateTool_Response * input,
  dsr_msgs2__srv__ConfigCreateTool_Response * output)
{
  if (!input || !output) {
    return false;
  }
  // success
  output->success = input->success;
  return true;
}

dsr_msgs2__srv__ConfigCreateTool_Response *
dsr_msgs2__srv__ConfigCreateTool_Response__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__ConfigCreateTool_Response * msg = (dsr_msgs2__srv__ConfigCreateTool_Response *)allocator.allocate(sizeof(dsr_msgs2__srv__ConfigCreateTool_Response), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(dsr_msgs2__srv__ConfigCreateTool_Response));
  bool success = dsr_msgs2__srv__ConfigCreateTool_Response__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
dsr_msgs2__srv__ConfigCreateTool_Response__destroy(dsr_msgs2__srv__ConfigCreateTool_Response * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    dsr_msgs2__srv__ConfigCreateTool_Response__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
dsr_msgs2__srv__ConfigCreateTool_Response__Sequence__init(dsr_msgs2__srv__ConfigCreateTool_Response__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__ConfigCreateTool_Response * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(dsr_msgs2__srv__ConfigCreateTool_Response)) {
      return false;
    }
    data = (dsr_msgs2__srv__ConfigCreateTool_Response *)allocator.zero_allocate(size, sizeof(dsr_msgs2__srv__ConfigCreateTool_Response), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = dsr_msgs2__srv__ConfigCreateTool_Response__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        dsr_msgs2__srv__ConfigCreateTool_Response__fini(&data[i - 1]);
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
dsr_msgs2__srv__ConfigCreateTool_Response__Sequence__fini(dsr_msgs2__srv__ConfigCreateTool_Response__Sequence * array)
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
      dsr_msgs2__srv__ConfigCreateTool_Response__fini(&array->data[i]);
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

dsr_msgs2__srv__ConfigCreateTool_Response__Sequence *
dsr_msgs2__srv__ConfigCreateTool_Response__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__ConfigCreateTool_Response__Sequence * array = (dsr_msgs2__srv__ConfigCreateTool_Response__Sequence *)allocator.allocate(sizeof(dsr_msgs2__srv__ConfigCreateTool_Response__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = dsr_msgs2__srv__ConfigCreateTool_Response__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
dsr_msgs2__srv__ConfigCreateTool_Response__Sequence__destroy(dsr_msgs2__srv__ConfigCreateTool_Response__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    dsr_msgs2__srv__ConfigCreateTool_Response__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
dsr_msgs2__srv__ConfigCreateTool_Response__Sequence__are_equal(const dsr_msgs2__srv__ConfigCreateTool_Response__Sequence * lhs, const dsr_msgs2__srv__ConfigCreateTool_Response__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!dsr_msgs2__srv__ConfigCreateTool_Response__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
dsr_msgs2__srv__ConfigCreateTool_Response__Sequence__copy(
  const dsr_msgs2__srv__ConfigCreateTool_Response__Sequence * input,
  dsr_msgs2__srv__ConfigCreateTool_Response__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(dsr_msgs2__srv__ConfigCreateTool_Response)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(dsr_msgs2__srv__ConfigCreateTool_Response);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    dsr_msgs2__srv__ConfigCreateTool_Response * data =
      (dsr_msgs2__srv__ConfigCreateTool_Response *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!dsr_msgs2__srv__ConfigCreateTool_Response__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          dsr_msgs2__srv__ConfigCreateTool_Response__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!dsr_msgs2__srv__ConfigCreateTool_Response__copy(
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
// #include "dsr_msgs2/srv/detail/config_create_tool__functions.h"

bool
dsr_msgs2__srv__ConfigCreateTool_Event__init(dsr_msgs2__srv__ConfigCreateTool_Event * msg)
{
  if (!msg) {
    return false;
  }
  // info
  if (!service_msgs__msg__ServiceEventInfo__init(&msg->info)) {
    dsr_msgs2__srv__ConfigCreateTool_Event__fini(msg);
    return false;
  }
  // request
  if (!dsr_msgs2__srv__ConfigCreateTool_Request__Sequence__init(&msg->request, 0)) {
    dsr_msgs2__srv__ConfigCreateTool_Event__fini(msg);
    return false;
  }
  // response
  if (!dsr_msgs2__srv__ConfigCreateTool_Response__Sequence__init(&msg->response, 0)) {
    dsr_msgs2__srv__ConfigCreateTool_Event__fini(msg);
    return false;
  }
  return true;
}

void
dsr_msgs2__srv__ConfigCreateTool_Event__fini(dsr_msgs2__srv__ConfigCreateTool_Event * msg)
{
  if (!msg) {
    return;
  }
  // info
  service_msgs__msg__ServiceEventInfo__fini(&msg->info);
  // request
  dsr_msgs2__srv__ConfigCreateTool_Request__Sequence__fini(&msg->request);
  // response
  dsr_msgs2__srv__ConfigCreateTool_Response__Sequence__fini(&msg->response);
}

bool
dsr_msgs2__srv__ConfigCreateTool_Event__are_equal(const dsr_msgs2__srv__ConfigCreateTool_Event * lhs, const dsr_msgs2__srv__ConfigCreateTool_Event * rhs)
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
  if (!dsr_msgs2__srv__ConfigCreateTool_Request__Sequence__are_equal(
      &(lhs->request), &(rhs->request)))
  {
    return false;
  }
  // response
  if (!dsr_msgs2__srv__ConfigCreateTool_Response__Sequence__are_equal(
      &(lhs->response), &(rhs->response)))
  {
    return false;
  }
  return true;
}

bool
dsr_msgs2__srv__ConfigCreateTool_Event__copy(
  const dsr_msgs2__srv__ConfigCreateTool_Event * input,
  dsr_msgs2__srv__ConfigCreateTool_Event * output)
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
  if (!dsr_msgs2__srv__ConfigCreateTool_Request__Sequence__copy(
      &(input->request), &(output->request)))
  {
    return false;
  }
  // response
  if (!dsr_msgs2__srv__ConfigCreateTool_Response__Sequence__copy(
      &(input->response), &(output->response)))
  {
    return false;
  }
  return true;
}

dsr_msgs2__srv__ConfigCreateTool_Event *
dsr_msgs2__srv__ConfigCreateTool_Event__create(void)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__ConfigCreateTool_Event * msg = (dsr_msgs2__srv__ConfigCreateTool_Event *)allocator.allocate(sizeof(dsr_msgs2__srv__ConfigCreateTool_Event), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(dsr_msgs2__srv__ConfigCreateTool_Event));
  bool success = dsr_msgs2__srv__ConfigCreateTool_Event__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
dsr_msgs2__srv__ConfigCreateTool_Event__destroy(dsr_msgs2__srv__ConfigCreateTool_Event * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    dsr_msgs2__srv__ConfigCreateTool_Event__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
dsr_msgs2__srv__ConfigCreateTool_Event__Sequence__init(dsr_msgs2__srv__ConfigCreateTool_Event__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__ConfigCreateTool_Event * data = NULL;

  if (size) {
    if (size > SIZE_MAX / sizeof(dsr_msgs2__srv__ConfigCreateTool_Event)) {
      return false;
    }
    data = (dsr_msgs2__srv__ConfigCreateTool_Event *)allocator.zero_allocate(size, sizeof(dsr_msgs2__srv__ConfigCreateTool_Event), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = dsr_msgs2__srv__ConfigCreateTool_Event__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        dsr_msgs2__srv__ConfigCreateTool_Event__fini(&data[i - 1]);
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
dsr_msgs2__srv__ConfigCreateTool_Event__Sequence__fini(dsr_msgs2__srv__ConfigCreateTool_Event__Sequence * array)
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
      dsr_msgs2__srv__ConfigCreateTool_Event__fini(&array->data[i]);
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

dsr_msgs2__srv__ConfigCreateTool_Event__Sequence *
dsr_msgs2__srv__ConfigCreateTool_Event__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  dsr_msgs2__srv__ConfigCreateTool_Event__Sequence * array = (dsr_msgs2__srv__ConfigCreateTool_Event__Sequence *)allocator.allocate(sizeof(dsr_msgs2__srv__ConfigCreateTool_Event__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = dsr_msgs2__srv__ConfigCreateTool_Event__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
dsr_msgs2__srv__ConfigCreateTool_Event__Sequence__destroy(dsr_msgs2__srv__ConfigCreateTool_Event__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    dsr_msgs2__srv__ConfigCreateTool_Event__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
dsr_msgs2__srv__ConfigCreateTool_Event__Sequence__are_equal(const dsr_msgs2__srv__ConfigCreateTool_Event__Sequence * lhs, const dsr_msgs2__srv__ConfigCreateTool_Event__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!dsr_msgs2__srv__ConfigCreateTool_Event__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
dsr_msgs2__srv__ConfigCreateTool_Event__Sequence__copy(
  const dsr_msgs2__srv__ConfigCreateTool_Event__Sequence * input,
  dsr_msgs2__srv__ConfigCreateTool_Event__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    if (input->size > SIZE_MAX / sizeof(dsr_msgs2__srv__ConfigCreateTool_Event)) {
      return false;
    }
    const size_t allocation_size =
      input->size * sizeof(dsr_msgs2__srv__ConfigCreateTool_Event);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    dsr_msgs2__srv__ConfigCreateTool_Event * data =
      (dsr_msgs2__srv__ConfigCreateTool_Event *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!dsr_msgs2__srv__ConfigCreateTool_Event__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          dsr_msgs2__srv__ConfigCreateTool_Event__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!dsr_msgs2__srv__ConfigCreateTool_Event__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
