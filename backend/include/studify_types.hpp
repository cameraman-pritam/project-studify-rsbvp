#ifndef STUDIFY_TYPES_HPP
#define STUDIFY_TYPES_HPP

#include <cstdint>
#include <map>
#include <optional>
#include <string>
#include <vector>

namespace studify {

// ============================================================================
// 1. STATIC SYLLABUS HIERARCHY (zero student-specific state)
//    Syllabus -> Subject -> Chapter -> Topic -> Concept
// ============================================================================

struct ConceptDef {
  std::string id;
  std::string name;
  std::string component_type = "theory"; // theory, practical, activity, etc.
  std::vector<std::string> prerequisites;
  std::vector<std::string> learning_objectives;
  std::optional<double> verified_importance; // nullopt when not explicitly published at concept level
  double effective_importance = 0.5;         // derived from verified chapter/subject evidence when available
};

struct TopicDef {
  std::string id;
  std::string name;
  std::string component_type = "theory";
  std::vector<ConceptDef> concepts;
};

struct ChapterDef {
  std::string id;
  std::string name;
  std::string chapter_number;
  std::string component_type = "theory";
  std::optional<double> verified_marks;
  std::optional<double> verified_importance;
  double derived_importance = 0.5;
  std::vector<TopicDef> topics;
};

struct SubjectDef {
  std::string id;
  std::string name;
  std::string canonical_subject;
  std::string subject_code;
  std::optional<double> total_marks;
  std::vector<ChapterDef> chapters;
};

struct SyllabusDef {
  std::string id;
  std::string name;
  std::string board;
  int grade_class = 11;
  std::string academic_year = "2026-27";
  std::string curriculum_status;
  std::vector<SubjectDef> subjects;
};

// Flattened view referencing static syllabus nodes without duplicating data
struct ConceptRef {
  std::string syllabus_id;
  std::string subject_id;
  std::string subject_name;
  std::string chapter_id;
  std::string chapter_name;
  std::string topic_id;
  std::string topic_name;
  const ConceptDef *concept_def = nullptr;
};

// ============================================================================
// 2. STUDENT PROFILE & AVAILABILITY
// ============================================================================

struct TimeWindow {
  int start_minute = 1020; // e.g., 17:00 = 1020
  int end_minute = 1200;   // e.g., 20:00 = 1200
  double durationHours() const {
    return (end_minute > start_minute)
               ? static_cast<double>(end_minute - start_minute) / 60.0
               : 0.0;
  }
};

struct DayAvailability {
  int day_offset = 0; // 0 = today / planning start
  std::string date;   // YYYY-MM-DD
  bool is_rest_day = false;
  double max_hours = 6.0;
  std::vector<TimeWindow> windows;

  double availableHours() const {
    if (is_rest_day) {
      return 0.0;
    }
    if (windows.empty()) {
      return max_hours;
    }
    double sum = 0.0;
    for (const auto &w : windows) {
      sum += w.durationHours();
    }
    return std::min(max_hours, sum);
  }
};

struct AvailabilityConfig {
  int planning_days = 30;
  double default_daily_hours = 6.0;
  int off_days_per_week = 1;
  double min_session_hours = 0.5;
  double max_session_hours = 2.0;
  double break_hours = 0.25;
  std::string start_date = "2026-12-08";
  std::vector<DayAvailability> custom_days; // optional per-day overrides
  std::map<std::string, double> subject_deadlines_days; // subject/chapter/concept -> days until deadline
};

struct StudentProfile {
  std::string student_id = "student-default";
  std::string name = "Aarav Sharma";
  std::string email = "aarav.rsbvp@studify.local";
  std::string target_syllabus_id = "jee";
  int target_year = 2027;
  AvailabilityConfig availability;
  std::string created_at;
  std::string updated_at;
};

// ============================================================================
// 3. STUDENT KNOWLEDGE STATE, OBSERVATIONS, ASSESSMENTS, SESSIONS
// ============================================================================

struct LearningObservation {
  double cumulative_hours = 0.0;
  double observed_mastery = 0.5;
  double weight = 1.0;
  std::string timestamp;
};

struct ConceptKnowledgeState {
  std::string student_id;
  std::string concept_id;

  // Beta evidence parameters (alpha0=1.0, beta0=1.0 neutral prior)
  double alpha = 1.0;
  double beta = 1.0;
  double mastery = 0.5;
  double uncertainty = 0.288675; // sqrt(1*1 / (4*3))

  bool first_pass_completed = false;
  double learning_hours_spent = 0.0;
  double revision_hours_spent = 0.0;

  // Learning curve parameters: M(h) = 1 - (1 - M0) * exp(-k * h)
  bool learning_rate_known = false;
  double learning_rate_k = 0.18; // provisional when !learning_rate_known
  double target_mastery = 0.85;
  std::vector<LearningObservation> observations;

  // Retention parameters: R(t) = exp(-t / S)
  double retention_stability_days = 5.0;
  double days_since_last_retrieval = 0.0;
  double current_retention = 1.0;
  std::string last_retrieval_at;
  std::string last_updated_at;
  int assessment_count = 0;
  int revision_count = 0;
};

struct AssessmentRecord {
  std::string assessment_id;
  std::string student_id;
  std::string concept_id;
  double marks_obtained = 0.0;
  double max_marks = 10.0;
  int total_questions = 1;
  int independent_questions = 1; // correlated questions don't multiply evidence
  double concept_coverage = 1.0; // [0, 1]
  double reliability = 1.0;      // [0, 1]
  std::string assessment_type = "diagnostic"; // diagnostic, practice, exam, revision_check
  std::string timestamp;
};

struct StudySessionRecord {
  std::string session_id;
  std::string student_id;
  std::string task_id;
  std::string concept_id;
  double duration_hours = 0.0;
  bool completed = true;
  double self_reported_progress = 1.0;
  double pre_mastery = 0.0;
  double post_mastery = 0.0;
  std::string session_type = "learning";
  std::string timestamp;
};

struct RevisionRecord {
  std::string revision_id;
  std::string student_id;
  std::string concept_id;
  double duration_hours = 0.5;
  double retrieval_score = 0.8; // normalized q in [0, 1]
  double stability_before = 5.0;
  double stability_after = 5.0;
  std::string timestamp;
};

// ============================================================================
// 4. TASKS, SCHEDULE, CONSTRAINTS, FEASIBILITY, RECALIBRATION
// ============================================================================

enum class TaskType {
  InitialLearning,
  GuidedPractice,
  IndependentPractice,
  RetrievalPractice,
  Assessment,
  Remediation,
  PracticalWork,
  Revision
};

inline std::string taskTypeToString(TaskType t) {
  switch (t) {
    case TaskType::InitialLearning: return "initial_learning";
    case TaskType::GuidedPractice: return "guided_practice";
    case TaskType::IndependentPractice: return "independent_practice";
    case TaskType::RetrievalPractice: return "retrieval_practice";
    case TaskType::Assessment: return "assessment";
    case TaskType::Remediation: return "remediation";
    case TaskType::PracticalWork: return "practical_work";
    case TaskType::Revision: return "revision";
  }
  return "initial_learning";
}

inline TaskType taskTypeFromString(const std::string &s) {
  if (s == "guided_practice") return TaskType::GuidedPractice;
  if (s == "independent_practice") return TaskType::IndependentPractice;
  if (s == "retrieval_practice") return TaskType::RetrievalPractice;
  if (s == "assessment") return TaskType::Assessment;
  if (s == "remediation") return TaskType::Remediation;
  if (s == "practical_work") return TaskType::PracticalWork;
  if (s == "revision") return TaskType::Revision;
  return TaskType::InitialLearning;
}

struct ConceptAnalysis {
  std::string concept_id;
  std::string concept_name;
  std::string chapter_id;
  std::string chapter_name;
  std::string subject_id;
  std::string subject_name;

  double mastery = 0.5;
  double uncertainty = 0.288675;
  double academic_importance = 0.5;
  double deficit = 0.5;
  double uncertainty_adjusted_deficit = 0.6;
  double learning_priority = 0.0;
  double revision_priority = 0.0;
  double normalized_priority_importance = 0.5; // normalized combination of importance & priority in [0, 1]

  bool learning_rate_known = false;
  double learning_rate_k = 0.18;
  double required_learning_hours = 0.0;
  double required_revision_hours = 0.0;
  double total_required_hours = 0.0;

  double retention = 1.0;
  double retention_stability_days = 5.0;
  double revision_due_in_days = 0.0; // negative means overdue
  bool prerequisites_satisfied = true;
};

struct StudyTask {
  std::string task_id;
  std::string concept_id;
  std::string concept_name;
  std::string chapter_id;
  std::string chapter_name;
  std::string subject_id;
  std::string subject_name;
  TaskType type = TaskType::InitialLearning;

  double estimated_duration_hours = 1.0;
  double expected_benefit = 0.0;
  double marginal_utility_per_hour = 0.0;
  std::vector<std::string> prerequisite_concept_ids;
  double deadline_days = 365.0;
  int earliest_day = 0;
  int latest_day = 365;
  bool eligible = true;
  bool completed = false;
  double confidence = 0.5;
  std::string rationale;
};

struct ScheduledSession {
  std::string session_id;
  std::string task_id;
  std::string concept_id;
  std::string concept_name;
  std::string chapter_id;
  std::string chapter_name;
  std::string subject_id;
  std::string subject_name;
  TaskType type = TaskType::InitialLearning;

  int day_index = 0; // 0-based
  std::string date;
  int start_minute = 1020;
  int end_minute = 1080;
  double allocated_hours = 1.0;
  double expected_benefit = 0.0;
  bool completed = false;
  bool recalibrated = false;
  std::string rationale;
};

struct ScheduleDay {
  int day_number = 1;
  int day_index = 0;
  std::string date;
  bool is_rest_day = false;
  double capacity_hours = 0.0;
  double hours_allocated = 0.0;
  std::vector<ScheduledSession> sessions;
};

struct FeasibilityReport {
  double total_required_hours = 0.0;
  double required_learning_hours = 0.0;
  double required_revision_hours = 0.0;
  double total_available_hours = 0.0;
  double allocated_hours = 0.0;
  double shortfall_hours = 0.0;
  double feasibility_ratio = 1.0; // min(1.0, available / required)
  bool is_feasible = true;
  std::string summary;
};

struct ObjectiveBreakdown {
  double total_score = 0.0;
  double learning_value = 0.0;
  double revision_value = 0.0;
  double deadline_value = 0.0;
  double overload_penalty = 0.0;
  double fragmentation_penalty = 0.0;
  double imbalance_penalty = 0.0;
  double spacing_penalty = 0.0;
  int local_opt_improvements = 0;
};

struct ConstraintCheckResult {
  bool valid = true;
  std::vector<std::string> violations;
};

struct ScheduleVersionDiff {
  int new_sessions = 0;
  int preserved_completed_sessions = 0;
  int removed_future_sessions = 0;
  std::string explanation;
};

struct StudySchedule {
  std::string schedule_id;
  std::string student_id;
  std::string syllabus_id;
  int version = 1;
  std::string created_at;
  std::string triggering_event = "INITIAL_GENERATION";
  std::string event_id;
  std::optional<int> previous_version;

  FeasibilityReport feasibility;
  ObjectiveBreakdown objective;
  ConstraintCheckResult validation;
  ScheduleVersionDiff diff;

  std::vector<ConceptAnalysis> concept_analyses;
  std::vector<ScheduleDay> days;
  std::vector<StudyTask> unscheduled_tasks;
  std::map<std::string, double> subject_hours;
};

} // namespace studify

#endif // STUDIFY_TYPES_HPP
