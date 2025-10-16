# Student Reflection Journal - Backend

This document provides instructions for setting up, running, and testing the backend service for the Student Reflection Journal project.

## Prerequisites

- **Docker**: Ensure you have Docker and Docker Compose installed and running on your system.

## Setup & Running

1.  **Clone the Repository**
    ```bash
    git clone <your-repo-url>
    cd project
    ```

2.  **Create Environment File**
    Create a file named `.env` in the project root directory. Copy the contents from the example below. This file provides credentials for the database.

    ```dotenv
    # .env
    POSTGRES_DB=srj
    POSTGRES_USER=srj
    POSTGRES_PASSWORD=srj123
    ```

3.  **Build and Run Services**
    Use Docker Compose to build the images and start the backend API, database, and MinIO services in the background.

    ```bash
    docker-compose up -d --build
    ```
    After this step, the API should be running and accessible at `http://localhost:8000`.

4.  **Seed the Database**
    Run the seed script to populate the database with initial data (users, courses, clinics, etc.). This command executes the script inside the running `api` container.

    ```bash
    docker-compose exec api python -m backend.seeds.main
    ```

## API Documentation

The API is self-documenting thanks to FastAPI. Once the service is running, you can access the interactive API documentation (Swagger UI) at:

[**http://localhost:8000/docs**](http://localhost:8000/docs)

## API Interface Testing with cURL

Here are some example `curl` commands to test the core API functionalities.

### 1. User Authentication

First, log in as the default student user to obtain a JWT access token. The password for all default users is `password`.

**Command:**
```bash
curl -X POST -H "Content-Type: application/x-www-form-urlencoded" -d "username=student@test.com&password=password" http://localhost:8000/auth/login
```

**Expected Result:**
You will receive a JSON object containing the access token. **Copy the `access_token` value** for use in subsequent requests.
```