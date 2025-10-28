"""
seed data for initializing the database.
based on DataDictionary_ReflectionJournal_v1.md
"""

COURSES = [
    {"code": "OPTM8512", "label": "Primary Care 1"},
    {"code": "OPTM8521", "label": "Contact Lens"},
    {"code": "OPTM8522", "label": "Primary Care 2"},
]

CLINICS = [
    {"code": "KENS", "label": "Kensington Clinic"},
    {"code": "RAND", "label": "Randwick Clinic"},
    {"code": "VISSCI", "label": "Vision Science Lab"},
    {"code": "EXT", "label": "External Placement"},
    {"code": "OTHER", "label": "Other"},
]

VISIT_TYPES = [
    {"code": "PRIMARY", "label": "Primary/Initial consultation"},
    {"code": "AFTERCARE", "label": "Aftercare"},
    {"code": "RED_EYE", "label": "Red eye"},
    {"code": "OTHER", "label": "Other"},
]

CL_TYPES = [
    {"code": "SPH_SOFT", "label": "Sph Soft CL"},
    {"code": "TORIC_SOFT", "label": "Toric Soft CL"},
    {"code": "MF_SOFT", "label": "Multifocal Soft CL"},
    {"code": "SPH_RGP_REF", "label": "Sph RGP – refractive error"},
    {"code": "TORIC_RGP_REF", "label": "Toric RGP – refractive error"},
    {"code": "RGP_KCN", "label": "Sph/Toric RGP – Keratoconus"},
    {"code": "MINISCLERAL", "label": "Specialty – Miniscleral/Scleral"},
    {"code": "OK", "label": "Specialty – Orthokeratology"},
    {"code": "PIGGYBACK", "label": "Specialty – Piggyback"},
    {"code": "OTHER_PRESBY", "label": "Other – CL for presbyopia"},
    {"code": "OTHER", "label": "Other"},
]

CL_INDICATIONS = [
    {"code": "MYOPIA", "label": "Myopia / Myopic astigmatism"},
    {"code": "MYOPIA_CONTROL", "label": "Myopia control (≤15 years)"},
    {"code": "HYPEROPIA", "label": "Hyperopia / Hyperopic astigmatism"},
    {"code": "PRESBYOPIA", "label": "Presbyopia"},
    {"code": "KCN", "label": "Keratoconus"},
    {"code": "THERAPEUTIC", "label": "Therapeutic use"},
    {"code": "OTHER", "label": "Other"},
]

SKILLS = [
    {"code": "SK_CONTACT_LENS_FIT_ASSESS", "label": "Contact lens fit assessment", "course_code": "OPTM8521"},
    {"code": "SK_ADV_ANTERIOR_IMAGING", "label": "Advanced anterior imaging", "course_code": "OPTM8521"},
    {"code": "SK_CL_DESIGN", "label": "Designing the CL", "course_code": "OPTM8521"},
    {"code": "SK_TEST_ORDERING", "label": "Structuring tests", "course_code": "OPTM8521"},
    {"code": "SK_COMMUNICATION", "label": "Communication", "course_code": "OPTM8521"},
    {"code": "SK_CL_HANDLING", "label": "CL handling", "course_code": "OPTM8521"},
    {"code": "SK_PROBLEM_SOLVING", "label": "Problem solving", "course_code": "OPTM8521"},
    {"code": "SK_EYE_EXAM", "label": "Eye examination", "course_code": "OPTM8521"},
    {"code": "SK_RECORD_KEEPING", "label": "Record keeping", "course_code": "OPTM8521"},
    {"code": "SKILL_OTHER", "label": "Other", "course_code": "OPTM8521"},
]

PC_CONSULT_TYPES = [
    {"code": "LASER_SCREEN", "label": "Laser screening", "course_code": "OPTM8522"},
    {"code": "FULL_DILATED", "label": "Full Dilated", "course_code": "OPTM8522"},
    {"code": "FULL_UNDILATED", "label": "Full Undilated", "course_code": "OPTM8522"},
    {"code": "DFE", "label": "DFE", "course_code": "OPTM8522"},
    {"code": "VF", "label": "VF", "course_code": "OPTM8522"},
    {"code": "DFE_VF", "label": "DFE & VF", "course_code": "OPTM8522"},
    {"code": "OTHER", "label": "Other", "course_code": "OPTM8522"},
]

PC_COMPETENCIES = [
    {"code": "PAT_HIST", "label": "Patient History", "course_code": "OPTM8522"},
    {"code": "EXAM_SKILLS", "label": "Examination Skills", "course_code": "OPTM8522"},
    {"code": "DIAG_SKILLS", "label": "Diagnostic Skills", "course_code": "OPTM8522"},
    {"code": "MGMT_SKILLS", "label": "Management Skills", "course_code": "OPTM8522"},
    {"code": "COMM_SKILLS", "label": "Communication Skills", "course_code": "OPTM8522"},
    {"code": "EVIDENCE_PRAC", "label": "Evidence-Based Practice", "course_code": "OPTM8522"},
    {"code": "PROFESSIONALISM", "label": "Professionalism", "course_code": "OPTM8522"},
    {"code": "SAFETY_PRAC", "label": "Safe Practice", "course_code": "OPTM8522"},
    {"code": "COLLAB_LEARNING", "label": "Collaborative Learning", "course_code": "OPTM8522"},
    {"code": "CULT_SENSITIVITY", "label": "Cultural Sensitivity", "course_code": "OPTM8522"},
    {"code": "SELF_REFLECTION", "label": "Self-Reflection", "course_code": "OPTM8522"},
    {"code": "ETHICAL_RESP", "label": "Ethical Responsibility", "course_code": "OPTM8522"},
    {"code": "TIME_MGMT", "label": "Time Management", "course_code": "OPTM8522"},
]

# sample users
# note: passwords are all 'password'
USERS = [
    {
        "email": "student@test.com", "password": "password",
        "role": "student", "display_name": "John Student"
    },
    {
        "email": "supervisor@test.com", "password": "password",
        "role": "supervisor", "display_name": "Jane Supervisor"
    },
    {
        "email": "convenor@test.com", "password": "password",
        "role": "convenor", "display_name": "Dr. Admin"
    }
]

