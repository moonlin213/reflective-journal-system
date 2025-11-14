"""
seed data for initializing the database.
based on DataDictionary_ReflectionJournal_v1.md
"""

COURSES = [
    {"code": "OPTM8512/22", "label": "OPTM8512/22"},
    {"code": "OPTM8521", "label": "OPTM8521"},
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
    {"code": "FULL_DFE", "label": "Full consultation including DFE"},
    {"code": "FULL_NO_DFE", "label": "Full consultation without DFE"},
    {"code": "DFE_ONLY", "label": "Dilated Fundus Examination (DFE)"},
    {"code": "VF_ONLY", "label": "Visual Field (VF) only"},
    {"code": "OTHER", "label": "Other"},
]

PC_COMPETENCIES = [
    {"code": "history_taking", "label": "History Taking"},
    {"code": "entrance_test", "label": "Entrance Test"},
    {"code": "refraction", "label": "Refraction"},
    {"code": "bv_accommodation", "label": "BV & Accommodation"},
    {"code": "anterior_eye", "label": "Anterior Eye"},
    {"code": "posterior_eye", "label": "Posterior Eye"},
    {"code": "intraocular_pressure", "label": "Intraocular Pressure"},
    {"code": "perimetry", "label": "Perimetry"},
    {"code": "ocular_imaging", "label": "Ocular Imaging"},
    {"code": "case_analysis", "label": "Case Analysis"},
    {"code": "plan_of_action", "label": "Plan of Action"},
    {"code": "dispensing_advice", "label": "Dispensing Advice"},
    {"code": "time_management", "label": "Time Management"},
    {"code": "professionalism", "label": "Professionalism"},
    {"code": "none", "label": "None"},
]

CL_COMPETENCIES = [
    {"code": "product_knowledge", "label": "Product Knowledge"},
    {"code": "patient_assessment", "label": "Patient assessment (suitability, initial assessment)"},
    {"code": "product_assessment", "label": "Product assessment (choosing appropriate products)"},
    {"code": "fitting_assessment", "label": "Fitting Assessment"},
    {"code": "detecting_complications", "label": "Detecting CL related complications"},
    {"code": "clinical_reasoning", "label": "Clinical reasoning (Ability to analyse and interpret clinical findings)"},
    {"code": "formulating_management_plans", "label": "Formulating appropriate management plans"},
    {"code": "communication", "label": "Communication (to patient and to supervisor)"},
    {"code": "professionalism", "label": "Professionalism"},
    {"code": "time_management", "label": "Time management"},
    {"code": "evidence_based_practice", "label": "Evidence-based practice"},
    {"code": "none", "label": "None"},
]

PC_SPECIAL_TECHNIQUES = [
    {"code": "gonioscopy", "label": "Gonioscopy"},
    {"code": "bio", "label": "BIO"},
    {"code": "funduscopy", "label": "Funduscopy"},
    {"code": "goldmann_tonometry", "label": "Goldmann tonometry"},
    {"code": "humphrey_visual_field", "label": "Humphrey Visual Field"},
    {"code": "oct", "label": "OCT"},
    {"code": "optos", "label": "Optos"},
    {"code": "pentacam", "label": "Pentacam"},
    {"code": "clarus", "label": "Clarus"},
    {"code": "other_imaging_device", "label": "Other imaging device"},
    {"code": "none", "label": "None"},
]

PC_PATIENT_CONDITIONS = [
    {"code": "myopia", "label": "Myopia"},
    {"code": "hyperopia", "label": "Hyperopia"},
    {"code": "astigmatism", "label": "Astigmatism"},
    {"code": "presbyopia", "label": "Presbyopia"},
    {"code": "amblyopia", "label": "Amblyopia"},
    {"code": "strabismus", "label": "Strabismus"},
    {"code": "other_bv_anomalies", "label": "Other BV anomalies"},
    {"code": "cataracts", "label": "Cataracts"},
    {"code": "corneal_conditions", "label": "Corneal conditions"},
    {"code": "ocular_surface_disorders", "label": "Ocular Surface / Tear Film disorders"},
    {"code": "other_anterior_eye_disease", "label": "Other Anterior eye disease"},
    {"code": "glaucoma", "label": "Glaucoma"},
    {"code": "peripheral_retina_disease", "label": "Peripheral Retina Disease"},
    {"code": "macular_degeneration", "label": "Macular degeneration"},
    {"code": "diabetic_retinopathy", "label": "Diabetic retinopathy"},
    {"code": "hypertensive_retinopathy", "label": "Hypertensive retinopathy"},
    {"code": "other_posterior_eye_disease", "label": "Other posterior eye disease"},
    {"code": "none", "label": "None"},
]

CL_LENS_TYPES = [
    {"code": "spherical_soft", "label": "Spherical Soft Contact Lenses"},
    {"code": "toric_soft", "label": "Toric Soft Contact Lenses"},
    {"code": "monovision_soft", "label": "Monovision Soft Contact Lenses"},
    {"code": "multifocal_soft", "label": "Multifocal Soft Contact Lenses"},
    {"code": "spherical_rgp", "label": "Spherical Rigid Gas Permeable Lenses"},
    {"code": "toric_rgp", "label": "Toric Rigid Gas Permeable Lenses"},
    {"code": "monovision_rgp", "label": "Monovision Rigid Gas Permeable Lenses"},
    {"code": "multifocal_rgp", "label": "Multifocal Rigid Gas Permeable Lenses"},
    {"code": "advanced_rgp", "label": "Advance Rigid Gas Permeable Lenses (e.g., keratoconus)"},
    {"code": "orthokeratology", "label": "Orthokeratology"},
    {"code": "none", "label": "None"},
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

