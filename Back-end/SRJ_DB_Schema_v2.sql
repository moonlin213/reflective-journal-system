
-- Student Reflection Journal - Database Schema v2 (PostgreSQL)
-- Generated: optimized merged design (dict_* + consultations + versioning + nested feedback audio/transcription)
-- Safe to run on a clean database. Requires PostgreSQL extensions: pgcrypto, citext

BEGIN;

-- Extensions
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS citext;

-- ===============
-- Common helpers
-- ===============

-- Updated-at auto touch
CREATE OR REPLACE FUNCTION fn_touch_updated_at()
RETURNS trigger AS $$
BEGIN
  NEW.updated_at := now();
  NEW.lock_version := COALESCE(OLD.lock_version, 0) + 1;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Word count aggregation for journal body fields
CREATE OR REPLACE FUNCTION fn_update_journal_word_count()
RETURNS trigger AS $$
DECLARE
  w1 INT := COALESCE(array_length(regexp_split_to_array(COALESCE(NEW.case_summary,''), '\s+'), 1), 0);
  w2 INT := COALESCE(array_length(regexp_split_to_array(COALESCE(NEW.self_eval_good,''), '\s+'), 1), 0);
  w3 INT := COALESCE(array_length(regexp_split_to_array(COALESCE(NEW.self_eval_improve,''), '\s+'), 1), 0);
BEGIN
  NEW.word_count := w1 + w2 + w3;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Enforce no more than 5 skills per journal
CREATE OR REPLACE FUNCTION fn_check_journal_skills_limit()
RETURNS trigger AS $$
DECLARE cnt INT;
BEGIN
  SELECT COUNT(*) INTO cnt FROM journal_skills WHERE journal_id = NEW.journal_id;
  IF (TG_OP = 'INSERT' AND cnt >= 5) THEN
    RAISE EXCEPTION 'No more than 5 skills per journal (%).', NEW.journal_id
      USING ERRCODE = '23514';
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;


-- ===================
-- Users & Assignments
-- ===================

CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email CITEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('student','supervisor','convenor')),
  display_name TEXT NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  lock_version INT NOT NULL DEFAULT 0
);
CREATE TRIGGER trg_users_touch BEFORE UPDATE ON users
FOR EACH ROW EXECUTE FUNCTION fn_touch_updated_at();

-- supervisor-student assignment (many-to-many)
CREATE TABLE assignments (
  id BIGSERIAL PRIMARY KEY,
  supervisor_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  student_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (supervisor_id, student_id)
);


-- ===============
-- Dictionary tables
-- ===============

CREATE TABLE dict_course (
  code TEXT PRIMARY KEY,              -- OPTM8512 / OPTM8521 / OPTM8521
  label TEXT NOT NULL,
  label_zh TEXT,
  active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE dict_clinic (
  id SERIAL PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  label TEXT NOT NULL,
  label_zh TEXT,
  active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE dict_visit_type (
  id SERIAL PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  label TEXT NOT NULL,
  label_zh TEXT,
  course_code TEXT REFERENCES dict_course(code),      -- optional scope to a course
  active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE dict_skill (
  id SERIAL PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  label TEXT NOT NULL,
  label_zh TEXT,
  course_code TEXT REFERENCES dict_course(code),      -- optional scope
  active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE dict_special_tech (
  id SERIAL PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  label TEXT NOT NULL,
  label_zh TEXT,
  course_code TEXT REFERENCES dict_course(code),
  active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE dict_condition (
  id SERIAL PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  label TEXT NOT NULL,
  label_zh TEXT,
  course_code TEXT REFERENCES dict_course(code),
  active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE dict_cl_type (         -- Contact Lens type
  id SERIAL PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  label TEXT NOT NULL,
  label_zh TEXT,
  active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE dict_cl_indication (   -- Main indication for CL
  id SERIAL PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  label TEXT NOT NULL,
  label_zh TEXT,
  active BOOLEAN NOT NULL DEFAULT TRUE
);

-- Optional: competency dictionary for Primary Care
CREATE TABLE dict_competency (
  id SERIAL PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  label TEXT NOT NULL,
  label_zh TEXT,
  course_code TEXT REFERENCES dict_course(code),
  active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE dict_pc_consult_type (
  id SERIAL PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  label TEXT NOT NULL,
  label_zh TEXT,
  course_code TEXT REFERENCES dict_course(code),
  active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE dict_pc_competency (
  id SERIAL PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  label TEXT NOT NULL,
  label_zh TEXT,
  course_code TEXT REFERENCES dict_course(code),
  active BOOLEAN NOT NULL DEFAULT TRUE
);


-- ===============
-- Consultations (shared encounter)
-- ===============

CREATE TABLE consultations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  course_code TEXT NOT NULL REFERENCES dict_course(code),
  clinic_id INT NOT NULL REFERENCES dict_clinic(id),
  visit_type_id INT NOT NULL REFERENCES dict_visit_type(id),
  clinic_other_text TEXT,
  visit_other_text TEXT,
  consultation_date DATE NOT NULL,
  consultation_time TIME NOT NULL,
  patient_initials TEXT NOT NULL,
  patient_local_id TEXT,
  patient_age_years INT NOT NULL CHECK (patient_age_years BETWEEN 0 AND 120),
  created_by UUID NOT NULL REFERENCES users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  lock_version INT NOT NULL DEFAULT 0
);
CREATE INDEX idx_consultations_date ON consultations(consultation_date DESC);
CREATE INDEX idx_consultations_clinic ON consultations(clinic_id);
CREATE INDEX idx_consultations_visit ON consultations(visit_type_id);
CREATE TRIGGER trg_consultations_touch BEFORE UPDATE ON consultations
FOR EACH ROW EXECUTE FUNCTION fn_touch_updated_at();


-- ===============
-- Journals & Versioning
-- ===============

CREATE TABLE journals (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  student_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  course_code TEXT NOT NULL REFERENCES dict_course(code),
  consultation_id UUID REFERENCES consultations(id) ON DELETE SET NULL,
  status TEXT NOT NULL CHECK (status IN ('draft','submitted')),
  case_summary TEXT NOT NULL,
  self_eval_good TEXT NOT NULL,
  self_eval_improve TEXT NOT NULL,
  concluding_comments TEXT,

  -- CL fields (nullable if not OPTM8521)
  cl_type_id INT REFERENCES dict_cl_type(id),
  cl_type_other_text TEXT,
  cl_main_indication_id INT REFERENCES dict_cl_indication(id),
  cl_indication_other_text TEXT,
  skills_other_text TEXT,

  -- PC fields (nullable if not OPTM8521)
  pc_consult_type_id INT REFERENCES dict_pc_consult_type(id),
  pc_consult_type_other_text TEXT,

  word_count INT,
  submitted_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  deleted_at TIMESTAMPTZ,
  lock_version INT NOT NULL DEFAULT 0
);
CREATE INDEX idx_journals_student ON journals(student_id);
CREATE INDEX idx_journals_status ON journals(status);
CREATE INDEX idx_journals_submitted_at ON journals(submitted_at DESC);
CREATE UNIQUE INDEX uq_journal_student_consultation
  ON journals(student_id, consultation_id) WHERE consultation_id IS NOT NULL;

CREATE TRIGGER trg_journals_touch BEFORE UPDATE ON journals
FOR EACH ROW EXECUTE FUNCTION fn_touch_updated_at();

CREATE TRIGGER trg_journals_word_count
BEFORE INSERT OR UPDATE OF case_summary, self_eval_good, self_eval_improve
ON journals
FOR EACH ROW EXECUTE FUNCTION fn_update_journal_word_count();


-- Skills M:N (≤5)
CREATE TABLE journal_skills (
  journal_id UUID NOT NULL REFERENCES journals(id) ON DELETE CASCADE,
  skill_id INT NOT NULL REFERENCES dict_skill(id),
  position SMALLINT CHECK (position BETWEEN 1 AND 5),
  PRIMARY KEY (journal_id, skill_id)
);
CREATE INDEX idx_journal_skills_journal ON journal_skills(journal_id);
CREATE TRIGGER trg_journal_skills_limit
BEFORE INSERT ON journal_skills
FOR EACH ROW EXECUTE FUNCTION fn_check_journal_skills_limit();

CREATE TABLE journal_competency_unsat (
  journal_id UUID NOT NULL REFERENCES journals(id) ON DELETE CASCADE,
  competency_id INT NOT NULL REFERENCES dict_pc_competency(id),
  PRIMARY KEY (journal_id, competency_id)
);

CREATE TABLE journal_sup_reflection (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  journal_id UUID UNIQUE NOT NULL REFERENCES journals(id) ON DELETE CASCADE,
  -- 8521 fields
  rating_1_to_5 SMALLINT CHECK (rating_1_to_5 BETWEEN 1 AND 5),
  considered_for_assessment BOOLEAN,
  sup_did_well TEXT,
  sup_improve_tips TEXT,
  overall_learn_apply TEXT,
  -- 8522 fields
  pc_feedback_received TEXT,
  pc_steps_for_improvement TEXT,
  locked_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  lock_version INT NOT NULL DEFAULT 0
);
CREATE TRIGGER trg_journal_sup_reflection_touch BEFORE UPDATE ON journal_sup_reflection
FOR EACH ROW EXECUTE FUNCTION fn_touch_updated_at();

CREATE TABLE journal_custom_qas (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  journal_id UUID NOT NULL REFERENCES journals(id) ON DELETE CASCADE,
  section_code TEXT NOT NULL,
  question TEXT NOT NULL,
  answer TEXT NOT NULL,
  "order" INT NOT NULL
);

-- (optional) Conditions & Special Techniques on journal
CREATE TABLE journal_conditions (
  journal_id UUID NOT NULL REFERENCES journals(id) ON DELETE CASCADE,
  condition_id INT NOT NULL REFERENCES dict_condition(id),
  PRIMARY KEY (journal_id, condition_id)
);
CREATE TABLE journal_special_techs (
  journal_id UUID NOT NULL REFERENCES journals(id) ON DELETE CASCADE,
  special_tech_id INT NOT NULL REFERENCES dict_special_tech(id),
  PRIMARY KEY (journal_id, special_tech_id)
);

-- Versions
CREATE TABLE journal_versions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  journal_id UUID NOT NULL REFERENCES journals(id) ON DELETE CASCADE,
  version_no INT NOT NULL,
  snapshot JSONB NOT NULL,                        -- freeze body & key metadata
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  created_by UUID REFERENCES users(id),
  UNIQUE (journal_id, version_no)
);

ALTER TABLE journals
  ADD COLUMN submitted_version_id UUID REFERENCES journal_versions(id);


-- ===============
-- Feedback & Audio & Transcription
-- ===============

CREATE TABLE feedback (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  journal_id UUID NOT NULL REFERENCES journals(id) ON DELETE CASCADE,
  supervisor_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  text TEXT NOT NULL,
  rating SMALLINT CHECK (rating BETWEEN 1 AND 5),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  lock_version INT NOT NULL DEFAULT 0
);
CREATE INDEX idx_feedback_journal ON feedback(journal_id);
CREATE INDEX idx_feedback_created ON feedback(created_at DESC);
CREATE TRIGGER trg_feedback_touch BEFORE UPDATE ON feedback
FOR EACH ROW EXECUTE FUNCTION fn_touch_updated_at();

CREATE TABLE audio_blobs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  feedback_id UUID NOT NULL REFERENCES feedback(id) ON DELETE CASCADE,
  object_key TEXT NOT NULL,
  content_type TEXT,
  size_bytes BIGINT CHECK (size_bytes IS NULL OR size_bytes >= 0),
  status TEXT NOT NULL DEFAULT 'uploaded' CHECK (status IN ('uploaded','processing','done','failed')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE transcripts (
  audio_blob_id UUID PRIMARY KEY REFERENCES audio_blobs(id) ON DELETE CASCADE,
  text TEXT,
  segments_json JSONB,
  engine TEXT,
  lang TEXT,
  confidence NUMERIC
);

-- Optional: externalized transcription job tracking
CREATE TABLE transcription_jobs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  feedback_id UUID NOT NULL REFERENCES feedback(id) ON DELETE CASCADE,
  audio_blob_id UUID NOT NULL REFERENCES audio_blobs(id) ON DELETE CASCADE,
  status TEXT NOT NULL CHECK (status IN ('queued','processing','done','failed')),
  progress NUMERIC CHECK (progress BETWEEN 0 AND 1),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TRIGGER trg_transcription_jobs_touch BEFORE UPDATE ON transcription_jobs
FOR EACH ROW EXECUTE FUNCTION fn_touch_updated_at();


-- ===============
-- Follow-ups & Prompts
-- ===============

CREATE TABLE followups (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  journal_id UUID NOT NULL REFERENCES journals(id) ON DELETE CASCADE,
  learnings TEXT NOT NULL,
  application TEXT NOT NULL,
  next_steps TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  created_by UUID REFERENCES users(id)
);
CREATE INDEX idx_followups_journal ON followups(journal_id);

CREATE TABLE prompts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  journal_id UUID NOT NULL REFERENCES journals(id) ON DELETE CASCADE,
  model TEXT,
  questions_json JSONB,        -- array of strings
  adopted_indices JSONB,       -- array of ints
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);


-- ===============
-- Analytics helpers (optional materialized views created separately)
-- ===============


-- ===============
-- Audit & Idempotency
-- ===============

CREATE TABLE audit_logs (
  id BIGSERIAL PRIMARY KEY,
  actor_id UUID REFERENCES users(id),
  action TEXT NOT NULL,             -- create/update/delete/submit/publish/transcribe_start/...
  target_type TEXT NOT NULL,        -- journal/feedback/audio/transcript/...
  target_id TEXT NOT NULL,
  before JSONB,
  after JSONB,
  request_id TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE idempotency_keys (
  key TEXT PRIMARY KEY,
  user_id UUID NOT NULL REFERENCES users(id),
  method TEXT NOT NULL,
  path TEXT NOT NULL,
  response_status INT NOT NULL,
  response_body JSONB NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMIT;
