# Data Dictionary & Clinical Mapping

This document describes the key data fields used in the Student Reflection Journal (SRJ) system.  
It maps each field to its data type, origin (clinical forms or project requirements), and usage across the application.


## 1. Journal Data (`journals` table)

This is the central table that stores all student reflection entries.  
It has been denormalised to include fields that were previously in a separate `consultations` table for simplicity.

### 1.1 Core journal fields

| Field Name      | Data Type | Description                                                | Source / Origin              | Used In |
| :-------------- | :-------- | :--------------------------------------------------------- | :--------------------------- | :------ |
| `id`            | UUID      | Primary key for the journal entry.                        | System-generated             | Journal Details, DOCX Export |
| `student_id`    | UUID      | FK to `users.id` for the author of the journal.           | System (current user)        | Journal List, Ownership Checks |
| `course_code`   | String    | Course code for this journal (e.g. `OPTM8512/22`, `OPTM8521`). | User input / Course selection | Journal Creation, Filters |
| `status`        | String    | Workflow status (`draft`, `submitted`, etc.).             | System-managed workflow      | Lists, Permissions, Analytics |
| `word_count`    | Integer   | Auto-calculated word count of key reflective fields.      | System-calculated            | Journal Details, Analytics |
| `submitted_at`  | DateTime  | Timestamp when the journal was submitted for feedback.    | System-managed               | Lists, Supervisor workload, Analytics |
| `created_at`    | DateTime  | When the journal draft was first created.                 | System-generated             | Ordering, Audit |
| `updated_at`    | DateTime  | When the journal was last updated.                        | System-generated             | Ordering, Audit |

---

### 1.2 Consultation fields

These fields describe the clinical consultation session and align with the Primary Care log and CL forms.

| Field Name            | Data Type | Description                                                  | Source / Origin                | Used In |
| :-------------------- | :-------- | :----------------------------------------------------------- | :----------------------------- | :------ |
| `clinic_id`           | Integer   | FK to `dict_clinic` (clinic / location).                    | User input (dropdown) / PC log | Journal Creation, Details |
| `visit_type_id`       | Integer   | FK to `dict_visit_type` (type of visit).                    | User input (dropdown) / PC log | Journal Creation, Details |
| `clinic_other_text`   | String?   | Free-text when “Other clinic” is selected.                  | User input                     | Journal Creation, Details |
| `visit_other_text`    | String?   | Free-text when “Other visit type” is selected.              | User input                     | Journal Creation, Details |
| `consultation_date`   | Date?     | Date of the patient consultation.                           | User input                     | Creation, Filters/Sorting |
| `consultation_time`   | Time?     | Time of the patient consultation.                           | User input                     | Journal Details |
| `patient_initials`    | String?   | Patient initials for anonymised identification.             | User input / PC log            | Details, DOCX Export |
| `patient_local_id`    | String?   | Local patient ID / record number if recorded.               | User input / clinical log      | Details, Export |
| `patient_age_years`   | Integer?  | Age of the patient in years.                                | User input / PC log            | Details, Export |

---

### 1.3 Case & self-evaluation fields

These fields contain the core reflective content and map to questions on OPTM8521 and Primary Care forms.

| Field Name             | Data Type | Description                                                   | Source / Origin                          | Used In |
| :--------------------- | :-------- | :------------------------------------------------------------ | :--------------------------------------- | :------ |
| `case_summary`         | Text      | Student’s summary of the clinical case (600 char limit).      | OPTM8521 & PC forms (“Case summary”)     | Creation, Details, CSV Export |
| `concluding_comments`  | Text?     | Student’s concluding thoughts / management notes.             | OPTM8521 & PC forms                      | Creation, Details |
| `self_eval_good`       | Text      | Reflection on what went well during the consultation.         | OPTM8521 & PC forms (“What went well”)   | Creation, Details, DOCX Export |
| `self_eval_improve`    | Text      | Reflection on areas that need improvement.                    | OPTM8521 & PC forms (“To improve…”)      | Creation, Details, DOCX Export |


---

### 1.4 Course-specific extras (PC / CL mapping)

These fields are conditionally used depending on `course_code`.  
They are stored in a separate “extras” structure at API level but persisted as columns and M2M relationships.

#### 1.4.1 Primary Care (PC)–specific fields

| Field Name                    | Data Type | Description                                                       | Source / Origin              | Used In |
| :---------------------------- | :-------- | :---------------------------------------------------------------- | :--------------------------- | :------ |
| `pc_consult_type_id`          | Integer?  | FK to `dict_pc_consult_type` (Primary Care consultation type).    | PC log (“Consult type”)      | PC Journal Creation, Details |
| `pc_consult_type_other_text`  | String?   | Free-text when “Other consult type” is selected.                  | User input                   | PC Journal Details |
| `pc_competency_unsat_ids`     | Int[]?    | IDs of unsatisfactory PC competencies (`dict_pc_competency`).     | PC log (“Unsatisfactory items”) | PC Creation, Details, CSV Export |
| `pc_special_techniques_ids`   | Int[]?    | IDs of special techniques used (`dict_pc_special_tech`).          | PC log (“Special techniques”) | PC Creation, Details |
| `pc_patient_conditions_ids`   | Int[]?    | IDs of observed patient conditions (`dict_pc_patient_condition`). | PC log (“Patient conditions”) | PC Creation, Details |

#### 1.4.2 Contact Lens (CL)–specific fields

| Field Name                 | Data Type | Description                                                        | Source / Origin                    | Used In |
| :------------------------- | :-------- | :----------------------------------------------------------------- | :--------------------------------- | :------ |
| `cl_type_id`              | Integer?  | CL consultation type (e.g. fit, aftercare), FK to CL type dict/enum. | OPTM8521 (“Type of CL appointment”) | CL Journal Creation, Details |
| `cl_type_other_text`      | String?   | Free-text when “Other CL type” is selected.                        | User input                         | CL Journal Details |
| `cl_competency_unsat_ids` | Int[]?    | IDs of unsatisfactory CL competencies (`dict_cl_competency`).      | OPTM8521 (“Unsatisfactory competencies”) | CL Creation, Details |
| `cl_lens_types_ids`       | Int[]?    | IDs of lens types used (`dict_cl_lens_type`).                      | OPTM8521 (“Lens type used”)        | CL Creation, Details |


---

### 1.5 Supervisor reflection (linked table)

Supervisor reflection is modelled as a separate table and linked 1–1 to `journals` via `journal_id`.

**Table:** `journal_supervisor_reflections`  
**Relationship:** one reflection per submitted journal (optional for drafts).

| Field Name                    | Data Type | Description                                                        |
| :---------------------------- | :-------- | :----------------------------------------------------------------- |
| `id`                          | UUID      | Primary key for the reflection record.                            |
| `journal_id`                  | UUID      | FK to `journals.id`.                                              |
| `rating_1_to_5`               | Int?      | Overall rating of the journal (1–5).                              |
| `considered_for_assessment`   | Bool?     | Whether this journal is considered for assessment.                |
| `sup_did_well`                | Text?     | What the student did well (supervisor view).                      |
| `sup_improve_tips`            | Text?     | Tips on how the student can improve.                              |
| `overall_learn_apply`         | Text?     | Student’s reflection on learning and application after feedback.  |
| `pc_feedback_received`        | Text?     | Summary of feedback received (Primary Care).                      |
| `pc_steps_for_improvement`    | Text?     | Planned steps for improvement (Primary Care).                     |
| `locked_at`                   | DateTime? | When the reflection was locked / finalised (if applicable).      |


---

### 1.6 Custom Q&A (extension fields)

Custom Q&A items allow the convenor to define extra questions in specific sections without changing the core schema.

**Table:** `journal_custom_qas`  
**Relationship:** a journal may have 0..N custom Q&A entries.

| Field Name     | Data Type | Description                                           |
| :------------- | :-------- | :---------------------------------------------------- |
| `id`           | UUID      | Primary key.                                         |
| `journal_id`   | UUID      | FK to `journals.id`.                                 |
| `section_code` | String    | Code indicating which screen/section this QA belongs to. |
| `question`     | String    | Custom question text.                                |
| `answer`       | String    | Student’s answer.                                    |
| `order`        | Integer   | Display order within the section.                    |


---

### 1.7 Follow-up notes

Follow-ups capture the student’s learning and next steps after receiving feedback.

**Table:** `followups`  
**Relationship:** a journal may have 0..N follow-up entries.

| Field Name     | Data Type | Description                                               |
| :------------- | :-------- | :-------------------------------------------------------- |
| `id`           | UUID      | Primary key.                                             |
| `journal_id`   | UUID      | FK to `journals.id`.                                     |
| `learnings`    | Text      | What the student learned from this case / feedback.      |
| `application`  | Text      | How the student plans to apply this learning in future.  |
| `next_steps`   | Text      | Concrete next actions / steps.                           |
| `created_at`   | DateTime  | When the follow-up entry was created.                    |
| `created_by`   | UUID?     | FK to `users.id` for the creator (normally the student). |


---

## 2. User Data (`users` table)

Stores user accounts and roles for RBAC and statistics.

| Field Name   | Data Type | Description                                      | Source / Origin   | Used In |
| :----------- | :-------- | :----------------------------------------------- | :---------------- | :------ |
| `id`         | UUID      | Primary key.                                     | System-generated  | Auth, Ownership, Supervisor links |
| `display_name` | String  | Full name of the user.                           | User registration | Lists, Journal Headers |
| `email`      | String    | Login email (unique).                            | User registration | Login, Invite, Contact |
| `role`       | String    | Role of the user: `student`, `supervisor`, `convenor`. | Admin / Registration | Authorization (RBAC), API responses |
| `is_active`  | Boolean   | Whether the account is active.                   | Admin-managed     | Access control |
| `created_at` | DateTime  | When the account was created.                    | System-generated  | Audit |
| `updated_at` | DateTime  | When the account was last updated.               | System-generated  | Audit |

---

## 3. Statistics & Analytics (derived fields)

These are not stored directly in tables but are computed from `journals`, `feedback` and related data, and exposed via analytics APIs.

| Field Name                 | Data Type | Description                                          | Used In |
| :------------------------- | :-------- | :--------------------------------------------------- | :------ |
| `total_journals`          | Integer   | Total number of journals created by a student.       | Student list (supervisor / convenor view) |
| `needs_feedback_count`    | Integer   | Number of submitted journals awaiting supervisor feedback. | Student list summary |
| `submit_count`            | Integer   | Total number of submitted journals (for analytics).  | Analytics overview |
| `on_time_rate`            | Number    | Proportion of journals submitted on time.           | Analytics overview |
| `supervisor_coverage_rate`| Number    | Percentage of submitted journals that received feedback. | Analytics overview |
| `feedback_turnaround_median_hours` | Number | Median turnaround time from submission to feedback (hours). | Analytics overview |

---

## 4. Dictionary Tables (`dict_*`)

Dictionary tables provide standardised options for dropdowns and checkboxes.  
All dictionary tables share a common structure:

| Common Field | Data Type | Description                                 |
| :----------- | :-------- | :------------------------------------------ |
| `id`         | Integer   | Primary key.                                |
| `code`       | String    | Stable code used for internal references.   |
| `label`      | String    | English display label.                      |
| `label_zh`   | String?   | Optional Chinese display label for i18n.    |
| `active`     | Boolean   | Whether the option is active/visible.       |

### 4.1 List of dictionary tables

| Dictionary Table              | Description                                   | Source / Origin |
| :---------------------------- | :-------------------------------------------- | :-------------- |
| `dict_course`                | List of available courses.                    | Project specification |
| `dict_clinic`                | Clinics / locations used in PC logs.          | Primary Care log |
| `dict_visit_type`            | Types of patient visits.                      | Primary Care log |
| `dict_pc_consult_type`       | Primary Care consultation types.              | Primary Care log |
| `dict_pc_competency`         | Primary Care competencies.                    | Primary Care log |
| `dict_cl_competency`         | Contact Lens (CL) competencies.               | OPTM8521 form |
| `dict_pc_special_tech`       | Primary Care special techniques.              | Primary Care log |
| `dict_pc_patient_condition`  | Patient conditions for Primary Care.          | Primary Care log |
| `dict_cl_lens_type`          | Contact lens types used in CL clinics.        | OPTM8521 form |

