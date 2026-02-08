# API Contract: Tasks

**Feature Branch**: `001-full-stack-todo-app`
**Created**: 2026-01-10

## Base URL
`/api/v1/users/{user_id}/tasks`

## Authentication
All endpoints require a valid JWT in the `Authorization: Bearer <token>` header.
The `user_id` in the URL path MUST match the `user_id` encoded in the JWT.

## Endpoints

### 1. Create a Task

- **Endpoint**: `/` (relative to base URL)
- **Method**: `POST`
- **Description**: Creates a new task for the specified user.
- **Request Body (JSON)**:
    ```json
    {
      "title": "Buy groceries",
      "description": "Milk, eggs, bread, vegetables"
    }
    ```
    - `title`: (string, required) The title of the task.
    - `description`: (string, optional) A detailed description of the task.
- **Responses**:
    - **201 Created**: Task successfully created.
        ```json
        {
          "id": "uuid-of-new-task",
          "title": "Buy groceries",
          "description": "Milk, eggs, bread, vegetables",
          "is_completed": false,
          "user_id": "uuid-of-owner",
          "created_at": "2026-01-10T15:00:00Z",
          "updated_at": "2026-01-10T15:00:00Z"
        }
        ```
    - **400 Bad Request**: Invalid input (e.g., empty title).
    - **401 Unauthorized**: Missing or invalid JWT.
    - **403 Forbidden**: `user_id` in URL does not match JWT `user_id`.

### 2. Get All Tasks for a User

- **Endpoint**: `/` (relative to base URL)
- **Method**: `GET`
- **Description**: Retrieves all tasks belonging to the specified user.
- **Responses**:
    - **200 OK**: List of tasks.
        ```json
        [
          {
            "id": "uuid-of-task-1",
            "title": "Buy groceries",
            "description": "Milk, eggs, bread, vegetables",
            "is_completed": false,
            "user_id": "uuid-of-owner",
            "created_at": "2026-01-10T15:00:00Z",
            "updated_at": "2026-01-10T15:00:00Z"
          },
          {
            "id": "uuid-of-task-2",
            "title": "Walk the dog",
            "description": null,
            "is_completed": true,
            "user_id": "uuid-of-owner",
            "created_at": "2026-01-09T10:00:00Z",
            "updated_at": "2026-01-09T10:30:00Z"
          }
        ]
        ```
    - **401 Unauthorized**: Missing or invalid JWT.
    - **403 Forbidden**: `user_id` in URL does not match JWT `user_id`.
    - **404 Not Found**: User does not exist (though this should be caught by authentication/authorization layers).

### 3. Get a Single Task

- **Endpoint**: `/{task_id}` (relative to base URL)
- **Method**: `GET`
- **Description**: Retrieves a specific task by its ID for the specified user.
- **Responses**:
    - **200 OK**: Task details.
        ```json
        {
          "id": "uuid-of-task",
          "title": "Buy groceries",
          "description": "Milk, eggs, bread, vegetables",
          "is_completed": false,
          "user_id": "uuid-of-owner",
          "created_at": "2026-01-10T15:00:00Z",
          "updated_at": "2026-01-10T15:00:00Z"
        }
        ```
    - **401 Unauthorized**: Missing or invalid JWT.
    - **403 Forbidden**: `user_id` in URL does not match JWT `user_id` OR task `task_id` does not belong to `user_id`.
    - **404 Not Found**: Task not found.

### 4. Update a Task

- **Endpoint**: `/{task_id}` (relative to base URL)
- **Method**: `PUT`
- **Description**: Updates an existing task for the specified user.
- **Request Body (JSON)**:
    ```json
    {
      "title": "Buy organic groceries",
      "description": "Organic milk, free-range eggs, whole wheat bread",
      "is_completed": true
    }
    ```
    - `title`: (string, optional) New title for the task.
    - `description`: (string, optional) New description for the task.
    - `is_completed`: (boolean, optional) New completion status for the task.
- **Responses**:
    - **200 OK**: Task successfully updated.
        ```json
        {
          "id": "uuid-of-task",
          "title": "Buy organic groceries",
          "description": "Organic milk, free-range eggs, whole wheat bread",
          "is_completed": true,
          "user_id": "uuid-of-owner",
          "created_at": "2026-01-10T15:00:00Z",
          "updated_at": "2026-01-10T16:00:00Z"
        }
        ```
    - **400 Bad Request**: Invalid input.
    - **401 Unauthorized**: Missing or invalid JWT.
    - **403 Forbidden**: `user_id` in URL does not match JWT `user_id` OR task `task_id` does not belong to `user_id`.
    - **404 Not Found**: Task not found.

### 5. Delete a Task

- **Endpoint**: `/{task_id}` (relative to base URL)
- **Method**: `DELETE`
- **Description**: Deletes a specific task for the specified user.
- **Responses**:
    - **204 No Content**: Task successfully deleted.
    - **401 Unauthorized**: Missing or invalid JWT.
    - **403 Forbidden**: `user_id` in URL does not match JWT `user_id` OR task `task_id` does not belong to `user_id`.
    - **404 Not Found**: Task not found.

### 6. Mark Task as Complete/Incomplete

- **Endpoint**: `/{task_id}/complete`
- **Method**: `PATCH`
- **Description**: Toggles the completion status of a task for the specified user.
- **Request Body (JSON)**:
    ```json
    {
      "is_completed": true
    }
    ```
    - `is_completed`: (boolean, required) The new completion status for the task.
- **Responses**:
    - **200 OK**: Task status successfully updated.
        ```json
        {
          "id": "uuid-of-task",
          "title": "Buy groceries",
          "description": "Milk, eggs, bread, vegetables",
          "is_completed": true,
          "user_id": "uuid-of-owner",
          "created_at": "2026-01-10T15:00:00Z",
          "updated_at": "2026-01-10T16:30:00Z"
        }
        ```
    - **400 Bad Request**: Invalid input.
    - **401 Unauthorized**: Missing or invalid JWT.
    - **403 Forbidden**: `user_id` in URL does not match JWT `user_id` OR task `task_id` does not belong to `user_id`.
    - **404 Not Found**: Task not found.