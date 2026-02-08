# Data Model: Full-Stack Todo Application

**Feature Branch**: `001-full-stack-todo-app`
**Created**: 2026-01-10

## Entities

### User

**Description**: Represents an individual user of the Todo application.
**Key Attributes**:
- `id`: UUID (Primary Key) - Unique identifier for the user.
- `email`: String (Unique, Indexed) - User's email address, used for login.
- `password_hash`: String - Hashed password for secure storage.
- `created_at`: DateTime - Timestamp of user creation.
- `updated_at`: DateTime - Timestamp of last update to user information.

**Relationships**:
- One-to-Many with `Task`: A user can have multiple tasks. (One `User` has many `Tasks`).

**Validation Rules**:
- `email`: Must be a valid email format, unique, and not null.
- `password_hash`: Must not be null.

### Task

**Description**: Represents a single todo item belonging to a user.
**Key Attributes**:
- `id`: UUID (Primary Key) - Unique identifier for the task.
- `title`: String - The main description or title of the task.
- `description`: Optional String - A more detailed description of the task.
- `is_completed`: Boolean - Indicates if the task is completed (default: False).
- `user_id`: UUID (Foreign Key to `User.id`, Indexed) - Links the task to its owning user.
- `created_at`: DateTime - Timestamp of task creation.
- `updated_at`: DateTime - Timestamp of last update to task information.

**Relationships**:
- Many-to-One with `User`: A task belongs to one user. (Many `Tasks` belong to one `User`).

**Validation Rules**:
- `title`: Must not be null and should have a reasonable length (e.g., 1-255 characters).
- `user_id`: Must reference an existing user.
- `is_completed`: Must be a boolean value.