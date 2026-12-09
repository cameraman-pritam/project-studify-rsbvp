import { createClient } from "@supabase/supabase-js"

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL || ""
const supabaseAnonKey =
  import.meta.env.VITE_SUPABASE_ANON_KEY ||
  import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY ||
  ""

export function isSupabaseConfigured() {
  return Boolean(supabaseUrl && supabaseAnonKey)
}

let client = null

export function getSupabaseClient() {
  if (!isSupabaseConfigured()) {
    return null
  }
  if (!client) {
    client = createClient(supabaseUrl, supabaseAnonKey)
  }
  return client
}

function requireSupabase() {
  const sb = getSupabaseClient()
  if (!sb) {
    throw new Error(
      "Supabase is not configured. Set VITE_SUPABASE_URL and VITE_SUPABASE_ANON_KEY in frontend/.env."
    )
  }
  return sb
}

// ============================================================================
// Student Profiles
// ============================================================================

export async function fetchSupabaseProfile(firebaseUid) {
  const sb = requireSupabase()
  const { data, error } = await sb
    .from("student_profiles")
    .select("*")
    .eq("firebase_uid", firebaseUid)
    .maybeSingle()
  if (error) throw new Error(error.message)
  return data
}

export async function upsertSupabaseProfile(profile) {
  const sb = requireSupabase()
  const payload = {
    ...profile,
    updated_at: new Date().toISOString(),
  }
  const { data, error } = await sb
    .from("student_profiles")
    .upsert(payload, { onConflict: "firebase_uid" })
    .select()
    .single()
  if (error) throw new Error(error.message)
  return data
}

// ============================================================================
// School Blueprints (Supabase Storage + Postgres)
// ============================================================================

export async function uploadSchoolBlueprintToSupabase(
  firebaseUid,
  file,
  parsedSyllabus,
  title
) {
  const sb = requireSupabase()
  const safeName = file.name.replace(/[^a-zA-Z0-9._-]/g, "_")
  const storagePath = `${firebaseUid}/${Date.now()}-${safeName}`

  const { error: uploadErr } = await sb.storage
    .from("blueprints")
    .upload(storagePath, file, { upsert: true })
  if (uploadErr) throw new Error(`Blueprint storage upload failed: ${uploadErr.message}`)

  const { data: pub } = sb.storage.from("blueprints").getPublicUrl(storagePath)

  const { data, error } = await sb
    .from("school_blueprints")
    .insert({
      firebase_uid: firebaseUid,
      title: title || parsedSyllabus.name || file.name,
      file_name: file.name,
      file_type: file.type || "application/octet-stream",
      storage_path: storagePath,
      public_url: pub?.publicUrl || null,
      parsed_syllabus: parsedSyllabus,
    })
    .select()
    .single()
  if (error) throw new Error(error.message)
  return data
}

export async function listSchoolBlueprintsFromSupabase(firebaseUid) {
  const sb = requireSupabase()
  const { data, error } = await sb
    .from("school_blueprints")
    .select("*")
    .eq("firebase_uid", firebaseUid)
    .order("created_at", { ascending: false })
  if (error) throw new Error(error.message)
  return data || []
}

// ============================================================================
// Concept Knowledge States (Importance, Priority, Beta Mastery, Retention)
// ============================================================================

export async function fetchConceptStatesFromSupabase(firebaseUid, syllabusId) {
  const sb = requireSupabase()
  const { data, error } = await sb
    .from("concept_states")
    .select("*")
    .eq("firebase_uid", firebaseUid)
    .eq("syllabus_id", syllabusId)
  if (error) throw new Error(error.message)
  return data || []
}

export async function upsertConceptStatesToSupabase(firebaseUid, syllabusId, analyses) {
  const sb = requireSupabase()
  if (!analyses || analyses.length === 0) return []
  const now = new Date().toISOString()
  const rows = analyses.map((ca) => ({
    firebase_uid: firebaseUid,
    syllabus_id: syllabusId,
    concept_id: ca.concept_id,
    concept_name: ca.concept_name || ca.concept_id,
    subject_name: ca.subject_name || "",
    chapter_name: ca.chapter_name || "",
    alpha: ca.alpha ?? 1.0,
    beta: ca.beta ?? 1.0,
    mastery: ca.mastery ?? 0.5,
    uncertainty: ca.uncertainty ?? 0.2887,
    academic_importance: ca.academic_importance ?? 0.5,
    learning_priority: ca.learning_priority ?? 0.0,
    revision_priority: ca.revision_priority ?? 0.0,
    normalized_priority_importance: ca.normalized_priority_importance ?? 0.5,
    first_pass_completed: Boolean(ca.first_pass_completed || (ca.mastery ?? 0) >= 0.5),
    learning_hours_spent: ca.learning_hours_spent ?? 0.0,
    revision_hours_spent: ca.revision_hours_spent ?? 0.0,
    learning_rate_known: Boolean(ca.learning_rate_known),
    learning_rate_k: ca.learning_rate_k ?? 0.18,
    retention_stability_days: ca.retention_stability_days ?? 5.0,
    current_retention: ca.current_retention ?? ca.retention ?? 1.0,
    assessment_count: ca.assessment_count ?? 0,
    revision_count: ca.revision_count ?? 0,
    observations: ca.observations ?? [],
    updated_at: now,
  }))

  const { data, error } = await sb
    .from("concept_states")
    .upsert(rows, { onConflict: "firebase_uid,syllabus_id,concept_id" })
    .select()
  if (error) throw new Error(error.message)
  return data || []
}

// ============================================================================
// Schedules
// ============================================================================

export async function saveScheduleToSupabase(firebaseUid, schedule) {
  const sb = requireSupabase()
  await sb
    .from("study_schedules")
    .update({ is_current: false })
    .eq("firebase_uid", firebaseUid)
    .eq("is_current", true)

  const { data, error } = await sb
    .from("study_schedules")
    .insert({
      firebase_uid: firebaseUid,
      syllabus_id: schedule.syllabus_id,
      version: schedule.version,
      triggering_event: schedule.triggering_event || "SCHEDULE_GENERATED",
      feasibility: schedule.feasibility || {},
      objective: schedule.objective || {},
      diff: schedule.diff || {},
      schedule_payload: schedule,
      is_current: true,
    })
    .select()
    .single()
  if (error) throw new Error(error.message)
  return data
}

export async function fetchCurrentScheduleFromSupabase(firebaseUid) {
  const sb = requireSupabase()
  const { data, error } = await sb
    .from("study_schedules")
    .select("*")
    .eq("firebase_uid", firebaseUid)
    .eq("is_current", true)
    .order("version", { ascending: false })
    .limit(1)
    .maybeSingle()
  if (error) throw new Error(error.message)
  return data
}

export async function fetchScheduleHistoryFromSupabase(firebaseUid) {
  const sb = requireSupabase()
  const { data, error } = await sb
    .from("study_schedules")
    .select("*")
    .eq("firebase_uid", firebaseUid)
    .order("version", { ascending: false })
    .limit(20)
  if (error) throw new Error(error.message)
  return data || []
}

export async function updateSchedulePayloadInSupabase(rowId, schedulePayload) {
  const sb = requireSupabase()
  const { data, error } = await sb
    .from("study_schedules")
    .update({ schedule_payload: schedulePayload })
    .eq("id", rowId)
    .select()
    .single()
  if (error) throw new Error(error.message)
  return data
}

// ============================================================================
// AI-Generated DPP Sets & Tests
// ============================================================================

export async function saveDppSetToSupabase(firebaseUid, dpp) {
  const sb = requireSupabase()
  const { data, error } = await sb
    .from("dpp_sets")
    .insert({
      firebase_uid: firebaseUid,
      syllabus_id: dpp.syllabus_id,
      subject_name: dpp.subject_name,
      chapter_name: dpp.chapter_name,
      topics: dpp.topics || [],
      weightage_context: dpp.weightage_context || "",
      questions: dpp.questions || [],
    })
    .select()
    .single()
  if (error) throw new Error(error.message)
  return data
}

export async function listDppSetsFromSupabase(firebaseUid) {
  const sb = requireSupabase()
  const { data, error } = await sb
    .from("dpp_sets")
    .select("*")
    .eq("firebase_uid", firebaseUid)
    .order("created_at", { ascending: false })
    .limit(20)
  if (error) throw new Error(error.message)
  return data || []
}

export async function createStudyTestInSupabase(firebaseUid, testPayload) {
  const sb = requireSupabase()
  const { data, error } = await sb
    .from("study_tests")
    .insert({
      firebase_uid: firebaseUid,
      syllabus_id: testPayload.syllabus_id,
      day_number: testPayload.day_number,
      status: "available",
      topics: testPayload.topics || [],
      questions: testPayload.questions || [],
    })
    .select()
    .single()
  if (error) throw new Error(error.message)
  return data
}

export async function listStudyTestsFromSupabase(firebaseUid) {
  const sb = requireSupabase()
  const { data, error } = await sb
    .from("study_tests")
    .select("*")
    .eq("firebase_uid", firebaseUid)
    .order("created_at", { ascending: false })
    .limit(25)
  if (error) throw new Error(error.message)
  return data || []
}

export async function completeStudyTestInSupabase(testId, completion) {
  const sb = requireSupabase()
  const { data, error } = await sb
    .from("study_tests")
    .update({
      status: "completed",
      student_responses: completion.student_responses,
      ann_results: completion.ann_results,
      overall_score: completion.overall_score,
      lagging_concepts: completion.lagging_concepts || [],
      completed_at: new Date().toISOString(),
    })
    .eq("id", testId)
    .select()
    .single()
  if (error) throw new Error(error.message)
  return data
}

// ============================================================================
// Leaderboards
// ============================================================================

export async function upsertLeaderboardEntry(entry) {
  const sb = requireSupabase()
  const { data, error } = await sb
    .from("leaderboard_entries")
    .upsert(
      {
        ...entry,
        updated_at: new Date().toISOString(),
      },
      { onConflict: "firebase_uid" }
    )
    .select()
    .single()
  if (error) throw new Error(error.message)
  return data
}

export async function fetchLeaderboardEntries() {
  const sb = requireSupabase()
  const { data, error } = await sb
    .from("leaderboard_entries")
    .select("*")
    .order("score_points", { ascending: false })
    .limit(50)
  if (error) throw new Error(error.message)
  return data || []
}
