"""
seed data for initializing the database.
based on DataDictionary_ReflectionJournal_v1.md
"""

COURSES = [
    {"code": "OPTM8512/21", "label": "OPTM8512/21"},
    {"code": "OPTM8522", "label": "OPTM8522"},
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
    {"code": "CL_INITIAL_NO_FIT", "label": "Contact Lense Initial Assessment (no fit)"},
    {"code": "CL_INITIAL_AND_FIT", "label": "Contact Lense Initial Assessment and initial Fit"},
    {"code": "CL_DELIVERY", "label": "Contact Lense Delivery"},
    {"code": "CL_AFTERCARE", "label": "Contact Lense Aftercare"},
    {"code": "CL_TEACH", "label": "Contact LenseTeach"},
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
    {"code": "SK_CONTACT_LENS_FIT_ASSESS", "label": "Contact lens fit assessment", "course_code": "OPTM8512/21"},
    {"code": "SK_ADV_ANTERIOR_IMAGING", "label": "Advanced anterior imaging", "course_code": "OPTM8512/21"},
    {"code": "SK_CL_DESIGN", "label": "Designing the CL", "course_code": "OPTM8512/21"},
    {"code": "SK_TEST_ORDERING", "label": "Structuring tests", "course_code": "OPTM8512/21"},
    {"code": "SK_COMMUNICATION", "label": "Communication", "course_code": "OPTM8512/21"},
    {"code": "SK_CL_HANDLING", "label": "CL handling", "course_code": "OPTM8512/21"},
    {"code": "SK_PROBLEM_SOLVING", "label": "Problem solving", "course_code": "OPTM8512/21"},
    {"code": "SK_EYE_EXAM", "label": "Eye examination", "course_code": "OPTM8512/21"},
    {"code": "SK_RECORD_KEEPING", "label": "Record keeping", "course_code": "OPTM8512/21"},
    {"code": "SKILL_OTHER", "label": "Other", "course_code": "OPTM8512/21"},
]

PC_CONSULT_TYPES = [
    {"code": "FULL_DFE", "label": "Full consultation including DFE", "course_code": "OPTM8522"},
    {"code": "FULL_NO_DFE", "label": "Full consultation without DFE", "course_code": "OPTM8522"},
    {"code": "DFE_ONLY", "label": "Dilated Fundus Examination (DFE)", "course_code": "OPTM8522"},
    {"code": "VF_ONLY", "label": "Visual Field (VF) only", "course_code": "OPTM8522"},
    {"code": "OTHER", "label": "Other", "course_code": "OPTM8522"},
]

PC_COMPETENCIES = [
    {"code": "history_taking", "label": "History Taking", "course_code": "OPTM8522"},
    {"code": "entrance_test", "label": "Entrance Test", "course_code": "OPTM8522"},
    {"code": "refraction", "label": "Refraction", "course_code": "OPTM8522"},
    {"code": "bv_accommodation", "label": "BV & Accommodation", "course_code": "OPTM8522"},
    {"code": "anterior_eye", "label": "Anterior Eye", "course_code": "OPTM8522"},
    {"code": "posterior_eye", "label": "Posterior Eye", "course_code": "OPTM8522"},
    {"code": "intraocular_pressure", "label": "Intraocular Pressure", "course_code": "OPTM8522"},
    {"code": "perimetry", "label": "Perimetry", "course_code": "OPTM8522"},
    {"code": "ocular_imaging", "label": "Ocular Imaging", "course_code": "OPTM8522"},
    {"code": "case_analysis", "label": "Case Analysis", "course_code": "OPTM8522"},
    {"code": "plan_of_action", "label": "Plan of Action", "course_code": "OPTM8522"},
    {"code": "dispensing_advice", "label": "Dispensing Advice", "course_code": "OPTM8522"},
    {"code": "time_management", "label": "Time Management", "course_code": "OPTM8522"},
    {"code": "professionalism", "label": "Professionalism", "course_code": "OPTM8522"},
    {"code": "none", "label": "None", "course_code": "OPTM8522"},
]

CL_COMPETENCIES = [
    {"code": "product_knowledge", "label": "Product Knowledge", "course_code": "OPTM8512/21"},
    {"code": "patient_assessment", "label": "Patient assessment (suitability, initial assessment)", "course_code": "OPTM8512/21"},
    {"code": "product_assessment", "label": "Product assessment (choosing appropriate products)", "course_code": "OPTM8512/21"},
    {"code": "fitting_assessment", "label": "Fitting Assessment", "course_code": "OPTM8512/21"},
    {"code": "detecting_complications", "label": "Detecting CL related complications", "course_code": "OPTM8512/21"},
    {"code": "clinical_reasoning", "label": "Clinical reasoning (Ability to analyse and interpret clinical findings)", "course_code": "OPTM8512/21"},
    {"code": "formulating_management_plans", "label": "Formulating appropriate management plans", "course_code": "OPTM8512/21"},
    {"code": "communication", "label": "Communication (to patient and to supervisor)", "course_code": "OPTM8512/21"},
    {"code": "professionalism", "label": "Professionalism", "course_code": "OPTM8512/21"},
    {"code": "time_management", "label": "Time management", "course_code": "OPTM8512/21"},
    {"code": "evidence_based_practice", "label": "Evidence-based practice", "course_code": "OPTM8512/21"},
    {"code": "none", "label": "None", "course_code": "OPTM8512/21"},
]

PC_SPECIAL_TECHNIQUES = [
    {"code": "gonioscopy", "label": "Gonioscopy", "course_code": "OPTM8522"},
    {"code": "bio", "label": "BIO", "course_code": "OPTM8522"},
    {"code": "funduscopy", "label": "Funduscopy", "course_code": "OPTM8522"},
    {"code": "goldmann_tonometry", "label": "Goldmann tonometry", "course_code": "OPTM8522"},
    {"code": "humphrey_visual_field", "label": "Humphrey Visual Field", "course_code": "OPTM8522"},
    {"code": "oct", "label": "OCT", "course_code": "OPTM8522"},
    {"code": "optos", "label": "Optos", "course_code": "OPTM8522"},
    {"code": "pentacam", "label": "Pentacam", "course_code": "OPTM8522"},
    {"code": "clarus", "label": "Clarus", "course_code": "OPTM8522"},
    {"code": "other_imaging_device", "label": "Other imaging device", "course_code": "OPTM8522"},
    {"code": "none", "label": "None", "course_code": "OPTM8522"},
]

PC_PATIENT_CONDITIONS = [
    {"code": "myopia", "label": "Myopia", "course_code": "OPTM8522"},
    {"code": "hyperopia", "label": "Hyperopia", "course_code": "OPTM8522"},
    {"code": "astigmatism", "label": "Astigmatism", "course_code": "OPTM8522"},
    {"code": "presbyopia", "label": "Presbyopia", "course_code": "OPTM8522"},
    {"code": "amblyopia", "label": "Amblyopia", "course_code": "OPTM8522"},
    {"code": "strabismus", "label": "Strabismus", "course_code": "OPTM8522"},
    {"code": "other_bv_anomalies", "label": "Other BV anomalies", "course_code": "OPTM8522"},
    {"code": "cataracts", "label": "Cataracts", "course_code": "OPTM8522"},
    {"code": "corneal_conditions", "label": "Corneal conditions", "course_code": "OPTM8522"},
    {"code": "ocular_surface_disorders", "label": "Ocular Surface / Tear Film disorders", "course_code": "OPTM8522"},
    {"code": "other_anterior_eye_disease", "label": "Other Anterior eye disease", "course_code": "OPTM8522"},
    {"code": "glaucoma", "label": "Glaucoma", "course_code": "OPTM8522"},
    {"code": "peripheral_retina_disease", "label": "Peripheral Retina Disease", "course_code": "OPTM8522"},
    {"code": "macular_degeneration", "label": "Macular degeneration", "course_code": "OPTM8522"},
    {"code": "diabetic_retinopathy", "label": "Diabetic retinopathy", "course_code": "OPTM8522"},
    {"code": "hypertensive_retinopathy", "label": "Hypertensive retinopathy", "course_code": "OPTM8522"},
    {"code": "other_posterior_eye_disease", "label": "Other posterior eye disease", "course_code": "OPTM8522"},
    {"code": "none", "label": "None", "course_code": "OPTM8522"},
]

# This seems to be a new list, maybe a replacement for CL_TYPES for multi-select
CL_LENS_TYPES = [
    {"code": "spherical_soft", "label": "Spherical Soft Contact Lenses", "course_code": "OPTM8512/21"},
    {"code": "toric_soft", "label": "Toric Soft Contact Lenses", "course_code": "OPTM8512/21"},
    {"code": "monovision_soft", "label": "Monovision Soft Contact Lenses", "course_code": "OPTM8512/21"},
    {"code": "multifocal_soft", "label": "Multifocal Soft Contact Lenses", "course_code": "OPTM8512/21"},
    {"code": "spherical_rgp", "label": "Spherical Rigid Gas Permeable Lenses", "course_code": "OPTM8512/21"},
    {"code": "toric_rgp", "label": "Toric Rigid Gas Permeable Lenses", "course_code": "OPTM8512/21"},
    {"code": "monovision_rgp", "label": "Monovision Rigid Gas Permeable Lenses", "course_code": "OPTM8512/21"},
    {"code": "multifocal_rgp", "label": "Multifocal Rigid Gas Permeable Lenses", "course_code": "OPTM8512/21"},
    {"code": "advanced_rgp", "label": "Advance Rigid Gas Permeable Lenses (e.g., keratoconus)", "course_code": "OPTM8512/21"},
    {"code": "orthokeratology", "label": "Orthokeratology", "course_code": "OPTM8512/21"},
    {"code": "none", "label": "None", "course_code": "OPTM8512/21"},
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

