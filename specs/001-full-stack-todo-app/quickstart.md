# Quickstart Guide: Full-Stack Todo Application

**Feature Branch**: `001-full-stack-todo-app`
**Created**: 2026-01-10

This guide provides basic instructions to get the Full-Stack Todo Application running for development.

## 1. Prerequisites

Ensure you have the following installed:
- Python 3.9+
- Node.js 18+
- Git
- Docker (optional, for local PostgreSQL if not using Neon)
- A Neon PostgreSQL account and connection string (DATABASE_URL)

## 2. Project Setup

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd todo-app-phase2
    git checkout 001-full-stack-todo-app
    ```

2.  **Environment Variables**:
    Create a `.env` file in the project root (or `backend/.env` and `frontend/.env` if separated).
    -   `DATABASE_URL="postgresql://user:password@host:port/database_name"` (from your Neon account)
    -   `BETTER_AUTH_SECRET="your_very_secret_key_here"` (a strong, random string)
    -   Other variables may be required for specific configurations.

## 3. Backend Setup (FastAPI)

1.  **Navigate to the backend directory**:
    ```bash
    cd backend
    ```

2.  **Create and activate a virtual environment**:
    ```bash
    python -m venv venv
    ./venv/Scripts/activate  # On Windows
    source venv/bin/activate # On macOS/Linux
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt # (assuming requirements.txt will be generated)
    # Or install directly:
    # pip install fastapi uvicorn sqlmodel python-dotenv
    ```

4.  **Run database migrations (if applicable)**:
    (Instructions for this will be detailed in a later planning phase, e.g., using Alembic or SQLModel's CLI)

5.  **Start the backend server**:
    ```bash
    uvicorn main:app --reload --port 8000
    ```
    The backend API will be available at `http://localhost:8000/`.

## 4. Frontend Setup (Next.js)

1.  **Navigate to the frontend directory**:
    ```bash
    cd frontend
    ```

2.  **Install dependencies**:
    ```bash
    npm install
    # or yarn install
    ```

3.  **Start the frontend development server**:
    ```bash
    npm run dev
    # or yarn dev
    ```
    The frontend application will be available at `http://localhost:3000/`.

## 5. Access the Application

-   Open your web browser and navigate to `http://localhost:3000/`.
-   Register a new user and start managing your tasks!
