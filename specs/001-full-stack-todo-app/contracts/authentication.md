# API Contract: Authentication

**Feature Branch**: `001-full-stack-todo-app`
**Created**: 2026-01-10

## Base URL
`/api/v1/auth`

## Endpoints

### 1. User Registration

- **Endpoint**: `/register`
- **Method**: `POST`
- **Description**: Registers a new user.
- **Request Body (JSON)**:
    ```json
    {
      "email": "user@example.com",
      "password": "strongpassword123"
    }
    ```
    - `email`: (string, required) A unique email address for the user.
    - `password`: (string, required) User's password (will be hashed by the backend).
- **Responses**:
    - **201 Created**: User successfully registered.
        ```json
        {
          "message": "User registered successfully",
          "user_id": "uuid-of-new-user"
        }
        ```
    - **400 Bad Request**: Invalid input (e.g., email format, weak password).
    - **409 Conflict**: Email already registered.

### 2. User Login

- **Endpoint**: `/login`
- **Method**: `POST`
- **Description**: Authenticates a user and issues a JWT.
- **Request Body (JSON)**:
    ```json
    {
      "email": "user@example.com",
      "password": "strongpassword123"
    }
    ```
    - `email`: (string, required) User's email address.
    - `password`: (string, required) User's password.
- **Responses**:
    - **200 OK**: User successfully authenticated.
        ```json
        {
          "access_token": "your.jwt.token.here",
          "token_type": "bearer"
        }
        ```
    - **401 Unauthorized**: Invalid credentials.