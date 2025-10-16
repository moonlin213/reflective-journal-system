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
    {"code": "HISTORY", "label": "History taking"},
    {"code": "ENTRANCE", "label": "Entrance tests"},
    {"code": "REFRACTION", "label": "Refraction"},
    {"code": "BV", "label": "Binocular vision assessment"},
    {"code": "CL_FIT", "label": "Contact lens fitting/assessment"},
    {"code": "ANT_SEG", "label": "Anterior segment exam"},
    {"code": "POST_SEG", "label": "Posterior segment exam"},
    {"code": "PAT_MGMT", "label": "Patient management & communication"},
    {"code": "RECORDS", "label": "Record keeping & documentation"},
    {"code": "SPECIAL", "label": "Special techniques"},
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

