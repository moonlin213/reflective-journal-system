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
```json
{"access_token":"...","token_type":"bearer"}
```

### 2. Fetch Dictionary Data (Courses)

**Command:**
```bash
curl -X GET http://localhost:8000/dicts/courses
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

### 3. Create Journal Entries (V3)

The process for creating a journal has been updated. You will need to create separate JSON payload files for each course.

**A. Create an OPTM8521 (Contact Lens) Journal**

Create a file named `journal_payload_8521.json` with the following content. This example creates a new consultation record along with the journal.

```json
{
    "course_code": "OPTM8521",
    "consultation": {
        "course_code": "OPTM8521",
        "clinic_id": 1,
        "visit_type_id": 1,
        "consultation_date": "2025-10-28",
        "consultation_time": "14:30:00",
        "patient_initials": "JD",
        "patient_age_years": 25
    },
    "case": {
        "summary": "Patient fit with toric soft contact lenses.",
        "concluding_comments": "Follow-up in one week."
    },
    "self_eval": {
        "good": "Good patient communication.",
        "improve": "Need to be more efficient with slit lamp."
    },
    "extras": {
        "cl_type_id": 2,
        "cl_main_indication_id": 1,
        "skills_top5_ids": [1, 2, 3, 4, 5]
    }
}
```

**Command:** (Use the student's token)
```bash
curl -X POST -H "Content-Type: application/json" -H "Authorization: Bearer [YOUR_TOKEN_HERE]" --data-binary "@journal_payload_8521.json" http://localhost:8000/journals
```
**Note:** Note the `id` from the created journal in the response. You will need it later.

**B. Create an OPTM8522 (Primary Care) Journal**

Create a file named `journal_payload_8522.json` with the following content.

```json
{
    "course_code": "OPTM8522",
    "consultation": {
        "course_code": "OPTM8522",
        "clinic_id": 2,
        "visit_type_id": 1,
        "consultation_date": "2025-10-29",
        "consultation_time": "10:00:00",
        "patient_initials": "AS",
        "patient_age_years": 55
    },
    "case": {
        "summary": "Routine check-up for a patient with presbyopia.",
        "concluding_comments": "Prescribed new multifocal glasses."
    },
    "self_eval": {
        "good": "Accurate refraction.",
        "improve": "Time management with visual field test."
    },
    "extras": {
        "pc_consult_type_id": 2,
        "pc_competency_unsat_ids": [1, 13]
    }
}
```

**Command:** (Use the student's token)
```bash
curl -X POST -H "Content-Type: application/json" -H "Authorization: Bearer [YOUR_TOKEN_HERE]" --data-binary "@journal_payload_8522.json" http://localhost:8000/journals
```

### 4. Submit a Journal

Once a journal is created as a draft, it can be submitted. This freezes the content and creates a version snapshot.

**Command:** (Replace `[JOURNAL_ID]` with the ID from the journal you created)
```bash
curl -X POST -H "Authorization: Bearer [YOUR_TOKEN_HERE]" http://localhost:8000/journals/[JOURNAL_ID]/submit
```

### 5. Add Student's Reflection on Supervisor Feedback

Before a student can add their reflection, a supervisor must first provide feedback on the journal.

**A. Create Supervisor Feedback**

First, log in as a supervisor to get a token.
```bash
curl -X POST -H "Content-Type: application/x-www-form-urlencoded" -d "username=supervisor@test.com&password=password" http://localhost:8000/auth/login
```

Now, use the supervisor token to post feedback on the journal you created.
**Command:** (Replace `[SUPERVISOR_TOKEN]` and `[JOURNAL_ID]`)
```bash
curl -X POST -H "Content-Type: application/json" -H "Authorization: Bearer [SUPERVISOR_TOKEN]" -d '{"text": "Good work on the patient communication. Please review the slit lamp procedure.", "rating": 4}' http://localhost:8000/journals/[JOURNAL_ID]/feedback
```

**B. Add Student's Reflection**

Create a file named `reflection_payload.json` for an OPTM8521 journal.

```json
{
    "rating_1_to_5": 5,
    "considered_for_assessment": true,
    "sup_did_well": "Supervisor provided clear and actionable feedback.",
    "sup_improve_tips": "More specific examples would be helpful.",
    "overall_learn_apply": "I learned the importance of double-checking the lens fit."
}
```

Now, the student can post their reflection.
**Command:** (Use the student's token and the same `[JOURNAL_ID]`)
```bash
curl -X PUT -H "Content-Type: application/json" -H "Authorization: Bearer [YOUR_TOKEN_HERE]" --data-binary "@reflection_payload.json" http://localhost:8000/journals/[JOURNAL_ID]/student-supervisor-feedback
```

### 6. Get All Journals for the Student

**Command:** (Use the student's token)
```bash
curl -X GET -H "Authorization: Bearer [YOUR_TOKEN_HERE]" http://localhost:8000/journals
```

### 7. User Role Management (Convenor Only)

These endpoints require a token from a user with the `convenor` role.

**A. Login as Convenor**

First, get a token for the convenor user.

**Command:**
```bash
curl -X POST -H "Content-Type: application/x-www-form-urlencoded" -d "username=convenor@test.com&password=password" http://localhost:8000/auth/login
```

**Expected Result:**
Copy the `access_token` from the response for the next steps.
```json
{"access_token":"...","token_type":"bearer"}
```

**B. Get All Users**

Use the convenor's token to fetch a list of all users in the system.

**Command:** (Replace `[CONVENOR_TOKEN_HERE]` with your token)
```bash
curl -X GET -H "Authorization: Bearer [CONVENOR_TOKEN_HERE]" http://localhost:8000/users
```

**Expected Result:**
You will get a JSON array of user objects. **Note the `id` of the student user** (`student@test.com`), as you will need it to change their role.
```json
[
  {
    "email": "student@test.com",
    "display_name": "John Student",
    "role": "student",
    "id": "...",
    "is_active": true,
    "created_at": "...",
    "updated_at": "..."
  },
  {
    "email": "supervisor@test.com",
    "display_name": "Jane Supervisor",
    "role": "supervisor",
    "id": "...",
    "is_active": true,
    "created_at": "...",
    "updated_at": "..."
  },
  {
    "email": "convenor@test.com",
    "display_name": "Dr. Admin",
    "role": "convenor",
    "id": "...",
    "is_active": true,
    "created_at": "...",
    "updated_at": "..."
  }
]
```

**C. Create a New User**

Use the convenor's token to create a new user.

**Command:** (Replace `[CONVENOR_TOKEN_HERE]` with your token)
```bash
curl -X POST -H "Content-Type: application/json" -H "Authorization: Bearer [CONVENOR_TOKEN_HERE]" -d '{"email": "new.student@test.com", "display_name": "New Student", "role": "student", "password": "newpassword123"}' http://localhost:8000/users
```

**Expected Result:**
The API will return the newly created user object. Note the `id` of this new user for the deletion step.
```json
{
  "email": "new.student@test.com",
  "display_name": "New Student",
  "role": "student",
  "id": "...",
  "is_active": true,
  "created_at": "...",
  "updated_at": "..."
}
```

**D. Update User Role**

Now, let's change the **original** student's role to a supervisor.

**Command:** (Replace `[CONVENOR_TOKEN_HERE]` and `[STUDENT_USER_ID]` with the correct values from step 5.B)
```bash
curl -X PUT -H "Content-Type: application/json" -H "Authorization: Bearer [CONVENOR_TOKEN_HERE]" -d "{\"role\": \"supervisor\"}" http://localhost:8000/users/[STUDENT_USER_ID]/role
```

**Expected Result:**
The API will return the updated user object, now with the role set to `supervisor`.
```json
{
  "email": "student@test.com",
  "display_name": "John Student",
  "role": "supervisor",
  "id": "...",
  "is_active": true,
  "created_at": "...",
  "updated_at": "..."
}
```

**E. Delete a User**

Finally, use the convenor's token to delete the user you just created.

**Command:** (Replace `[CONVENOR_TOKEN_HERE]` and `[NEW_STUDENT_ID]` with the correct values from step 5.C)
```bash
curl -X DELETE -H "Authorization: Bearer [CONVENOR_TOKEN_HERE]" http://localhost:8000/users/[NEW_STUDENT_ID]
```

**Expected Result:**
The API will return the details of the user that was just deleted.
```json
{
  "email": "new.student@test.com",
  "display_name": "New Student",
  "role": "student",
  "id": "...",
  "is_active": true,
  "created_at": "...",
  "updated_at": "..."
}
```

You can verify the change by running the "Get All Users" command again and observing the new role for the student account.

## Troubleshooting

### Resetting the Database

If you encounter persistent data issues or want to start from a clean slate, you can completely reset the database by running the following command. This will stop and delete all containers, **including the database data volume**.

```bash
docker-compose down -v
```

After running this, you will need to start again from **Step 3: Build and Run Services**.