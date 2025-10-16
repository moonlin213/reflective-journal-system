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
curl -X POST -H "Content-Type: application/x-www-form-urlencoded" -d "username=student@test.com&password=password" http://localhost:8000/auth/token
```

**Expected Result:**
You will receive a JSON object containing the access token. **Copy the `access_token` value** for use in subsequent requests.
```json
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOi...","token_type":"bearer"}
```

### 2. Fetch Dictionary Data (Courses)

Using the obtained token, you can fetch data from protected endpoints, such as the list of available courses.

**Command:** (Replace `[YOUR_TOKEN_HERE]` with the token you copied)
```bash
curl -X GET -H "Authorization: Bearer [YOUR_TOKEN_HERE]" http://localhost:8000/dicts/courses
```

**Expected Result:**
A JSON array of course objects, based on the seed data.
```json
[
  {
    "code": "OPTM8512",
    "label": "Primary Care 1",
    "label_zh": null,
    "active": true
  },
  {
    "code": "OPTM8521",
    "label": "Contact Lens",
    "label_zh": null,
    "active": true
  },
  {
    "code": "OPTM8522",
    "label": "Primary Care 2",
    "label_zh": null,
    "active": true
  }
]
```

### 3. Create a New Journal Entry

Create a new journal entry for the logged-in student.

**Command:** (Replace `[YOUR_TOKEN_HERE]` with your token)
```bash
curl -X POST -H "Content-Type: application/json" -H "Authorization: Bearer [YOUR_TOKEN_HERE]" -d "{\"status\": \"draft\", \"case_summary\": \"Patient presented with mild myopia.\", \"self_eval_good\": \"Good communication with patient.\", \"self_eval_improve\": \"Need to be faster with refraction.\"}" http://localhost:8000/journals/
```

**Expected Result:**
A JSON object of the newly created journal, including its server-generated `id`.
```json
{
  "status": "draft",
  "case_summary": "Patient presented with mild myopia.",
  "self_eval_good": "Good communication with patient.",
  "self_eval_improve": "Need to be faster with refraction.",
  "id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
  "student_id": "...",
  "word_count": 21,
  "submitted_at": null,
  "created_at": "...",
  "updated_at": "...",
  "deleted_at": null,
  "lock_version": 0,
  "consultation_id": null
}
```

### 4. Get All Journals for the Student

Retrieve a list of all journals created by the student, which should include the one just created.

**Command:** (Replace `[YOUR_TOKEN_HERE]` with your token)
```bash
curl -X GET -H "Authorization: Bearer [YOUR_TOKEN_HERE]" http://localhost:8000/journals/
```

**Expected Result:**
A JSON array containing all journal objects for this student.
```json
[
  {
    "status": "draft",
    "case_summary": "Patient presented with mild myopia.",
    "self_eval_good": "Good communication with patient.",
    "self_eval_improve": "Need to be faster with refraction.",
    "id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
    "student_id": "...",
    "word_count": 21,
    ...
  }
]
```
