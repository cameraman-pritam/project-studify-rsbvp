-- ============================================================================
-- Project Studify — Idempotent Supabase Postgres Schema & Storage Setup
-- Run directly in: Supabase Dashboard -> SQL Editor -> New Query
-- Auth model: Firebase Authentication (firebase_uid TEXT)
-- ============================================================================

create extension if not exists pgcrypto;

-- Shared updated_at trigger function
create or replace function public.studify_set_updated_at()
returns trigger
language plpgsql
set search_path = public
as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

-- 1. Student Profiles
create table if not exists public.student_profiles (
  firebase_uid text primary key,
  name text not null check (length(trim(name)) > 0),
  email text not null check (length(trim(email)) > 0),
  mobile_number text not null default '',
  school_name text not null default '',
  grade_class text not null default '11',
  board_stream text not null default 'CBSE',
  target_syllabus_id text not null default 'jee',
  selected_subjects jsonb not null default '[]'::jsonb,
  is_repeater boolean not null default false,
  days_remaining integer not null default 30 check (days_remaining >= 1 and days_remaining <= 1095),
  daily_hours numeric(4,2) not null default 6.0 check (daily_hours > 0 and daily_hours <= 16.0),
  off_days_per_week integer not null default 1 check (off_days_per_week >= 0 and off_days_per_week <= 6),
  active_blueprint_id uuid null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

drop trigger if exists trg_student_profiles_updated_at on public.student_profiles;
create trigger trg_student_profiles_updated_at
  before update on public.student_profiles
  for each row execute function public.studify_set_updated_at();

-- 2. Uploaded School Blueprints & Parsed Syllabi (Optional per student)
create table if not exists public.school_blueprints (
  id uuid primary key default gen_random_uuid(),
  firebase_uid text not null references public.student_profiles(firebase_uid) on delete cascade,
  title text not null check (length(trim(title)) > 0),
  file_name text not null,
  file_type text not null,
  storage_path text not null,
  public_url text null,
  parsed_syllabus jsonb not null,
  created_at timestamptz not null default now()
);
create index if not exists idx_blueprints_uid
  on public.school_blueprints(firebase_uid, created_at desc);

-- 3. Concept Knowledge States (Mastery, Importance, Priority, Normalized Score, Retention)
create table if not exists public.concept_states (
  firebase_uid text not null references public.student_profiles(firebase_uid) on delete cascade,
  syllabus_id text not null,
  concept_id text not null,
  concept_name text not null,
  subject_name text not null default '',
  chapter_name text not null default '',
  alpha numeric not null default 1.0 check (alpha > 0),
  beta numeric not null default 1.0 check (beta > 0),
  mastery numeric not null default 0.5 check (mastery >= 0 and mastery <= 1),
  uncertainty numeric not null default 0.2887 check (uncertainty >= 0),
  academic_importance numeric not null default 0.5 check (academic_importance >= 0 and academic_importance <= 1),
  learning_priority numeric not null default 0.0 check (learning_priority >= 0 and learning_priority <= 1),
  revision_priority numeric not null default 0.0 check (revision_priority >= 0 and revision_priority <= 1),
  normalized_priority_importance numeric not null default 0.5 check (normalized_priority_importance >= 0 and normalized_priority_importance <= 1),
  first_pass_completed boolean not null default false,
  learning_hours_spent numeric not null default 0.0 check (learning_hours_spent >= 0),
  revision_hours_spent numeric not null default 0.0 check (revision_hours_spent >= 0),
  learning_rate_known boolean not null default false,
  learning_rate_k numeric not null default 0.18 check (learning_rate_k > 0),
  retention_stability_days numeric not null default 5.0 check (retention_stability_days > 0),
  current_retention numeric not null default 1.0 check (current_retention >= 0 and current_retention <= 1),
  assessment_count integer not null default 0 check (assessment_count >= 0),
  revision_count integer not null default 0 check (revision_count >= 0),
  observations jsonb not null default '[]'::jsonb,
  updated_at timestamptz not null default now(),
  primary key (firebase_uid, syllabus_id, concept_id)
);
create index if not exists idx_concept_states_uid
  on public.concept_states(firebase_uid, syllabus_id);

drop trigger if exists trg_concept_states_updated_at on public.concept_states;
create trigger trg_concept_states_updated_at
  before update on public.concept_states
  for each row execute function public.studify_set_updated_at();

-- 4. Generated & Recalibrated Study Schedules
create table if not exists public.study_schedules (
  id uuid primary key default gen_random_uuid(),
  firebase_uid text not null references public.student_profiles(firebase_uid) on delete cascade,
  syllabus_id text not null,
  version integer not null check (version >= 1),
  triggering_event text not null default 'SCHEDULE_GENERATED',
  feasibility jsonb not null default '{}'::jsonb,
  objective jsonb not null default '{}'::jsonb,
  diff jsonb not null default '{}'::jsonb,
  schedule_payload jsonb not null,
  is_current boolean not null default true,
  created_at timestamptz not null default now()
);
create index if not exists idx_schedules_uid_ver
  on public.study_schedules(firebase_uid, version desc);
create index if not exists idx_schedules_current
  on public.study_schedules(firebase_uid, is_current) where is_current = true;

-- 5. AI-Generated Daily Practice Problem (DPP) Sets
create table if not exists public.dpp_sets (
  id uuid primary key default gen_random_uuid(),
  firebase_uid text not null references public.student_profiles(firebase_uid) on delete cascade,
  syllabus_id text not null,
  subject_name text not null,
  chapter_name text not null,
  topics jsonb not null default '[]'::jsonb,
  weightage_context text null,
  questions jsonb not null,
  created_at timestamptz not null default now()
);
create index if not exists idx_dpp_uid
  on public.dpp_sets(firebase_uid, created_at desc);

-- 6. Diagnostic Tests & Answer Evaluation Results
create table if not exists public.study_tests (
  id uuid primary key default gen_random_uuid(),
  firebase_uid text not null references public.student_profiles(firebase_uid) on delete cascade,
  syllabus_id text not null,
  day_number integer not null check (day_number >= 1),
  status text not null default 'available' check (status in ('available', 'completed')),
  topics jsonb not null default '[]'::jsonb,
  questions jsonb not null,
  student_responses jsonb null,
  ann_results jsonb null,
  overall_score numeric null check (overall_score is null or (overall_score >= 0 and overall_score <= 1)),
  lagging_concepts jsonb not null default '[]'::jsonb,
  created_at timestamptz not null default now(),
  completed_at timestamptz null
);
create index if not exists idx_tests_uid_status
  on public.study_tests(firebase_uid, status, created_at desc);

-- 7. Leaderboard Summary
create table if not exists public.leaderboard_entries (
  firebase_uid text primary key references public.student_profiles(firebase_uid) on delete cascade,
  student_name text not null,
  school_name text not null default '',
  board_stream text not null default '',
  grade_class text not null default '',
  is_repeater boolean not null default false,
  average_mastery numeric not null default 0.5 check (average_mastery >= 0 and average_mastery <= 1),
  completed_checkpoints integer not null default 0 check (completed_checkpoints >= 0),
  tests_completed integer not null default 0 check (tests_completed >= 0),
  total_study_hours numeric not null default 0.0 check (total_study_hours >= 0),
  score_points integer not null default 0 check (score_points >= 0),
  updated_at timestamptz not null default now()
);
create index if not exists idx_leaderboard_score
  on public.leaderboard_entries(score_points desc);

drop trigger if exists trg_leaderboard_updated_at on public.leaderboard_entries;
create trigger trg_leaderboard_updated_at
  before update on public.leaderboard_entries
  for each row execute function public.studify_set_updated_at();

-- 8. Private Storage Bucket for Optional School Blueprints
insert into storage.buckets (id, name, public)
values ('blueprints', 'blueprints', false)
on conflict (id) do nothing;

-- ============================================================================
-- SECURITY / ROW LEVEL SECURITY (RLS)
-- IMPORTANT:
-- Enable the RLS block below ONLY after linking Firebase in Supabase Dashboard:
--   Authentication -> Sign In / Providers -> Third-Party Auth -> Firebase
-- Until Firebase Third-Party Auth is linked, client requests using the
-- publishable/anon key do not carry a Supabase-verified Firebase JWT (`sub`),
-- so enabling `auth.jwt()->>'sub'` RLS would block reads/writes.
--
-- Once Firebase Third-Party Auth is enabled, uncomment and run:
--
-- alter table public.student_profiles enable row level security;
-- alter table public.school_blueprints enable row level security;
-- alter table public.concept_states enable row level security;
-- alter table public.study_schedules enable row level security;
-- alter table public.dpp_sets enable row level security;
-- alter table public.study_tests enable row level security;
-- alter table public.leaderboard_entries enable row level security;
--
-- create policy "own_profile" on public.student_profiles
--   for all using ((auth.jwt() ->> 'sub') = firebase_uid)
--   with check ((auth.jwt() ->> 'sub') = firebase_uid);
-- create policy "own_blueprints" on public.school_blueprints
--   for all using ((auth.jwt() ->> 'sub') = firebase_uid)
--   with check ((auth.jwt() ->> 'sub') = firebase_uid);
-- create policy "own_concept_states" on public.concept_states
--   for all using ((auth.jwt() ->> 'sub') = firebase_uid)
--   with check ((auth.jwt() ->> 'sub') = firebase_uid);
-- create policy "own_schedules" on public.study_schedules
--   for all using ((auth.jwt() ->> 'sub') = firebase_uid)
--   with check ((auth.jwt() ->> 'sub') = firebase_uid);
-- create policy "own_dpp_sets" on public.dpp_sets
--   for all using ((auth.jwt() ->> 'sub') = firebase_uid)
--   with check ((auth.jwt() ->> 'sub') = firebase_uid);
-- create policy "own_study_tests" on public.study_tests
--   for all using ((auth.jwt() ->> 'sub') = firebase_uid)
--   with check ((auth.jwt() ->> 'sub') = firebase_uid);
-- create policy "read_leaderboard" on public.leaderboard_entries
--   for select using (true);
-- create policy "write_own_leaderboard" on public.leaderboard_entries
--   for all using ((auth.jwt() ->> 'sub') = firebase_uid)
--   with check ((auth.jwt() ->> 'sub') = firebase_uid);
-- create policy "own_blueprint_files" on storage.objects
--   for all using (bucket_id = 'blueprints' and (storage.foldername(name))[1] = (auth.jwt() ->> 'sub'))
--   with check (bucket_id = 'blueprints' and (storage.foldername(name))[1] = (auth.jwt() ->> 'sub'));
-- ============================================================================
