#include "persistence.hpp"
#include <chrono>
#include <ctime>
#include <filesystem>
#include <iomanip>
#include <nlohmann/json.hpp>
#include <sqlite3.h>
#include <sstream>
#include <stdexcept>

namespace studify::persistence {

namespace fs = std::filesystem;

namespace {

std::string nowIso() {
  auto now = std::chrono::system_clock::now();
  std::time_t t = std::chrono::system_clock::to_time_t(now);
  std::tm tm{};
  gmtime_r(&t, &tm);
  std::ostringstream oss;
  oss << std::put_time(&tm, "%Y-%m-%dT%H:%M:%SZ");
  return oss.str();
}

struct StmtGuard {
  sqlite3_stmt *stmt = nullptr;
  ~StmtGuard() {
    if (stmt) {
      sqlite3_finalize(stmt);
    }
  }
};

std::string colText(sqlite3_stmt *stmt, int col) {
  const unsigned char *txt = sqlite3_column_text(stmt, col);
  return txt ? reinterpret_cast<const char *>(txt) : "";
}

nlohmann::json availabilityToJson(const AvailabilityConfig &a) {
  nlohmann::json custom = nlohmann::json::array();
  for (const auto &d : a.custom_days) {
    nlohmann::json wins = nlohmann::json::array();
    for (const auto &w : d.windows) {
      wins.push_back({{"start_minute", w.start_minute}, {"end_minute", w.end_minute}});
    }
    custom.push_back({{"day_offset", d.day_offset},
                      {"date", d.date},
                      {"is_rest_day", d.is_rest_day},
                      {"max_hours", d.max_hours},
                      {"windows", wins}});
  }
  return {
      {"planning_days", a.planning_days},
      {"default_daily_hours", a.default_daily_hours},
      {"off_days_per_week", a.off_days_per_week},
      {"min_session_hours", a.min_session_hours},
      {"max_session_hours", a.max_session_hours},
      {"break_hours", a.break_hours},
      {"start_date", a.start_date},
      {"custom_days", custom},
      {"subject_deadlines_days", a.subject_deadlines_days},
  };
}

AvailabilityConfig availabilityFromJson(const std::string &raw) {
  AvailabilityConfig a;
  if (raw.empty()) {
    return a;
  }
  try {
    auto j = nlohmann::json::parse(raw);
    a.planning_days = j.value("planning_days", a.planning_days);
    a.default_daily_hours = j.value("default_daily_hours", a.default_daily_hours);
    a.off_days_per_week = j.value("off_days_per_week", a.off_days_per_week);
    a.min_session_hours = j.value("min_session_hours", a.min_session_hours);
    a.max_session_hours = j.value("max_session_hours", a.max_session_hours);
    a.break_hours = j.value("break_hours", a.break_hours);
    a.start_date = j.value("start_date", a.start_date);
    if (j.contains("subject_deadlines_days") &&
        j["subject_deadlines_days"].is_object()) {
      a.subject_deadlines_days =
          j["subject_deadlines_days"].get<std::map<std::string, double>>();
    }
    if (j.contains("custom_days") && j["custom_days"].is_array()) {
      for (const auto &dj : j["custom_days"]) {
        DayAvailability d;
        d.day_offset = dj.value("day_offset", 0);
        d.date = dj.value("date", "");
        d.is_rest_day = dj.value("is_rest_day", false);
        d.max_hours = dj.value("max_hours", 6.0);
        if (dj.contains("windows") && dj["windows"].is_array()) {
          for (const auto &wj : dj["windows"]) {
            d.windows.push_back(
                {wj.value("start_minute", 1020), wj.value("end_minute", 1200)});
          }
        }
        a.custom_days.push_back(std::move(d));
      }
    }
  } catch (...) {
  }
  return a;
}

nlohmann::json scheduleToJson(const StudySchedule &s) {
  nlohmann::json days = nlohmann::json::array();
  for (const auto &d : s.days) {
    nlohmann::json sess = nlohmann::json::array();
    for (const auto &x : d.sessions) {
      sess.push_back({{"session_id", x.session_id},
                      {"task_id", x.task_id},
                      {"concept_id", x.concept_id},
                      {"concept_name", x.concept_name},
                      {"chapter_id", x.chapter_id},
                      {"chapter_name", x.chapter_name},
                      {"subject_id", x.subject_id},
                      {"subject_name", x.subject_name},
                      {"type", taskTypeToString(x.type)},
                      {"day_index", x.day_index},
                      {"date", x.date},
                      {"start_minute", x.start_minute},
                      {"end_minute", x.end_minute},
                      {"allocated_hours", x.allocated_hours},
                      {"expected_benefit", x.expected_benefit},
                      {"completed", x.completed},
                      {"recalibrated", x.recalibrated},
                      {"rationale", x.rationale}});
    }
    days.push_back({{"day_number", d.day_number},
                    {"day_index", d.day_index},
                    {"date", d.date},
                    {"is_rest_day", d.is_rest_day},
                    {"capacity_hours", d.capacity_hours},
                    {"hours_allocated", d.hours_allocated},
                    {"sessions", sess}});
  }

  nlohmann::json analyses = nlohmann::json::array();
  for (const auto &ca : s.concept_analyses) {
    analyses.push_back({{"concept_id", ca.concept_id},
                        {"concept_name", ca.concept_name},
                        {"chapter_id", ca.chapter_id},
                        {"chapter_name", ca.chapter_name},
                        {"subject_id", ca.subject_id},
                        {"subject_name", ca.subject_name},
                        {"mastery", ca.mastery},
                        {"uncertainty", ca.uncertainty},
                        {"academic_importance", ca.academic_importance},
                        {"deficit", ca.deficit},
                        {"uncertainty_adjusted_deficit", ca.uncertainty_adjusted_deficit},
                        {"learning_priority", ca.learning_priority},
                        {"revision_priority", ca.revision_priority},
                        {"learning_rate_known", ca.learning_rate_known},
                        {"learning_rate_k", ca.learning_rate_k},
                        {"required_learning_hours", ca.required_learning_hours},
                        {"required_revision_hours", ca.required_revision_hours},
                        {"total_required_hours", ca.total_required_hours},
                        {"retention", ca.retention},
                        {"retention_stability_days", ca.retention_stability_days},
                        {"revision_due_in_days", ca.revision_due_in_days},
                        {"prerequisites_satisfied", ca.prerequisites_satisfied}});
  }

  nlohmann::json unsched = nlohmann::json::array();
  for (const auto &u : s.unscheduled_tasks) {
    unsched.push_back({{"task_id", u.task_id},
                       {"concept_id", u.concept_id},
                       {"concept_name", u.concept_name},
                       {"type", taskTypeToString(u.type)},
                       {"estimated_duration_hours", u.estimated_duration_hours},
                       {"expected_benefit", u.expected_benefit}});
  }

  return {
      {"schedule_id", s.schedule_id},
      {"student_id", s.student_id},
      {"syllabus_id", s.syllabus_id},
      {"version", s.version},
      {"created_at", s.created_at},
      {"triggering_event", s.triggering_event},
      {"event_id", s.event_id},
      {"previous_version", s.previous_version.has_value()
                                 ? nlohmann::json(*s.previous_version)
                                 : nlohmann::json(nullptr)},
      {"feasibility",
       {{"total_required_hours", s.feasibility.total_required_hours},
        {"required_learning_hours", s.feasibility.required_learning_hours},
        {"required_revision_hours", s.feasibility.required_revision_hours},
        {"total_available_hours", s.feasibility.total_available_hours},
        {"allocated_hours", s.feasibility.allocated_hours},
        {"shortfall_hours", s.feasibility.shortfall_hours},
        {"feasibility_ratio", s.feasibility.feasibility_ratio},
        {"is_feasible", s.feasibility.is_feasible},
        {"summary", s.feasibility.summary}}},
      {"objective",
       {{"total_score", s.objective.total_score},
        {"learning_value", s.objective.learning_value},
        {"revision_value", s.objective.revision_value},
        {"deadline_value", s.objective.deadline_value},
        {"overload_penalty", s.objective.overload_penalty},
        {"fragmentation_penalty", s.objective.fragmentation_penalty},
        {"imbalance_penalty", s.objective.imbalance_penalty},
        {"spacing_penalty", s.objective.spacing_penalty},
        {"local_opt_improvements", s.objective.local_opt_improvements}}},
      {"validation",
       {{"valid", s.validation.valid}, {"violations", s.validation.violations}}},
      {"diff",
       {{"new_sessions", s.diff.new_sessions},
        {"preserved_completed_sessions", s.diff.preserved_completed_sessions},
        {"removed_future_sessions", s.diff.removed_future_sessions},
        {"explanation", s.diff.explanation}}},
      {"subject_hours", s.subject_hours},
      {"concept_analyses", analyses},
      {"days", days},
      {"unscheduled_tasks", unsched},
  };
}

std::optional<StudySchedule> scheduleFromJson(const std::string &raw) {
  try {
    auto j = nlohmann::json::parse(raw);
    StudySchedule s;
    s.schedule_id = j.at("schedule_id").get<std::string>();
    s.student_id = j.at("student_id").get<std::string>();
    s.syllabus_id = j.at("syllabus_id").get<std::string>();
    s.version = j.at("version").get<int>();
    s.created_at = j.value("created_at", "");
    s.triggering_event = j.value("triggering_event", "");
    s.event_id = j.value("event_id", "");
    if (j.contains("previous_version") && j["previous_version"].is_number_integer()) {
      s.previous_version = j["previous_version"].get<int>();
    }
    if (j.contains("feasibility") && j["feasibility"].is_object()) {
      const auto &f = j["feasibility"];
      s.feasibility.total_required_hours = f.value("total_required_hours", 0.0);
      s.feasibility.required_learning_hours = f.value("required_learning_hours", 0.0);
      s.feasibility.required_revision_hours = f.value("required_revision_hours", 0.0);
      s.feasibility.total_available_hours = f.value("total_available_hours", 0.0);
      s.feasibility.allocated_hours = f.value("allocated_hours", 0.0);
      s.feasibility.shortfall_hours = f.value("shortfall_hours", 0.0);
      s.feasibility.feasibility_ratio = f.value("feasibility_ratio", 1.0);
      s.feasibility.is_feasible = f.value("is_feasible", true);
      s.feasibility.summary = f.value("summary", "");
    }
    if (j.contains("objective") && j["objective"].is_object()) {
      const auto &o = j["objective"];
      s.objective.total_score = o.value("total_score", 0.0);
      s.objective.learning_value = o.value("learning_value", 0.0);
      s.objective.revision_value = o.value("revision_value", 0.0);
      s.objective.deadline_value = o.value("deadline_value", 0.0);
      s.objective.overload_penalty = o.value("overload_penalty", 0.0);
      s.objective.fragmentation_penalty = o.value("fragmentation_penalty", 0.0);
      s.objective.imbalance_penalty = o.value("imbalance_penalty", 0.0);
      s.objective.spacing_penalty = o.value("spacing_penalty", 0.0);
      s.objective.local_opt_improvements = o.value("local_opt_improvements", 0);
    }
    if (j.contains("validation") && j["validation"].is_object()) {
      s.validation.valid = j["validation"].value("valid", true);
      if (j["validation"].contains("violations") &&
          j["validation"]["violations"].is_array()) {
        s.validation.violations =
            j["validation"]["violations"].get<std::vector<std::string>>();
      }
    }
    if (j.contains("diff") && j["diff"].is_object()) {
      const auto &df = j["diff"];
      s.diff.new_sessions = df.value("new_sessions", 0);
      s.diff.preserved_completed_sessions =
          df.value("preserved_completed_sessions", 0);
      s.diff.removed_future_sessions = df.value("removed_future_sessions", 0);
      s.diff.explanation = df.value("explanation", "");
    }
    if (j.contains("subject_hours") && j["subject_hours"].is_object()) {
      s.subject_hours = j["subject_hours"].get<std::map<std::string, double>>();
    }
    if (j.contains("concept_analyses") && j["concept_analyses"].is_array()) {
      for (const auto &cj : j["concept_analyses"]) {
        ConceptAnalysis ca;
        ca.concept_id = cj.value("concept_id", "");
        ca.concept_name = cj.value("concept_name", "");
        ca.chapter_id = cj.value("chapter_id", "");
        ca.chapter_name = cj.value("chapter_name", "");
        ca.subject_id = cj.value("subject_id", "");
        ca.subject_name = cj.value("subject_name", "");
        ca.mastery = cj.value("mastery", 0.5);
        ca.uncertainty = cj.value("uncertainty", 0.28);
        ca.academic_importance = cj.value("academic_importance", 0.5);
        ca.deficit = cj.value("deficit", 0.5);
        ca.uncertainty_adjusted_deficit =
            cj.value("uncertainty_adjusted_deficit", 0.5);
        ca.learning_priority = cj.value("learning_priority", 0.0);
        ca.revision_priority = cj.value("revision_priority", 0.0);
        ca.learning_rate_known = cj.value("learning_rate_known", false);
        ca.learning_rate_k = cj.value("learning_rate_k", 0.18);
        ca.required_learning_hours = cj.value("required_learning_hours", 0.0);
        ca.required_revision_hours = cj.value("required_revision_hours", 0.0);
        ca.total_required_hours = cj.value("total_required_hours", 0.0);
        ca.retention = cj.value("retention", 1.0);
        ca.retention_stability_days = cj.value("retention_stability_days", 5.0);
        ca.revision_due_in_days = cj.value("revision_due_in_days", 0.0);
        ca.prerequisites_satisfied = cj.value("prerequisites_satisfied", true);
        s.concept_analyses.push_back(std::move(ca));
      }
    }
    if (j.contains("days") && j["days"].is_array()) {
      for (const auto &dj : j["days"]) {
        ScheduleDay d;
        d.day_number = dj.value("day_number", 1);
        d.day_index = dj.value("day_index", 0);
        d.date = dj.value("date", "");
        d.is_rest_day = dj.value("is_rest_day", false);
        d.capacity_hours = dj.value("capacity_hours", 0.0);
        d.hours_allocated = dj.value("hours_allocated", 0.0);
        if (dj.contains("sessions") && dj["sessions"].is_array()) {
          for (const auto &xj : dj["sessions"]) {
            ScheduledSession x;
            x.session_id = xj.value("session_id", "");
            x.task_id = xj.value("task_id", "");
            x.concept_id = xj.value("concept_id", "");
            x.concept_name = xj.value("concept_name", "");
            x.chapter_id = xj.value("chapter_id", "");
            x.chapter_name = xj.value("chapter_name", "");
            x.subject_id = xj.value("subject_id", "");
            x.subject_name = xj.value("subject_name", "");
            x.type = taskTypeFromString(xj.value("type", "initial_learning"));
            x.day_index = xj.value("day_index", 0);
            x.date = xj.value("date", "");
            x.start_minute = xj.value("start_minute", 540);
            x.end_minute = xj.value("end_minute", 600);
            x.allocated_hours = xj.value("allocated_hours", 1.0);
            x.expected_benefit = xj.value("expected_benefit", 0.0);
            x.completed = xj.value("completed", false);
            x.recalibrated = xj.value("recalibrated", false);
            x.rationale = xj.value("rationale", "");
            d.sessions.push_back(std::move(x));
          }
        }
        s.days.push_back(std::move(d));
      }
    }
    return s;
  } catch (...) {
    return std::nullopt;
  }
}

} // namespace

SqlitePersistenceStore::SqlitePersistenceStore(const std::string &db_path) {
  if (db_path != ":memory:") {
    fs::path p(db_path);
    if (p.has_parent_path() && !p.parent_path().empty()) {
      std::error_code ec;
      fs::create_directories(p.parent_path(), ec);
    }
  }
  if (sqlite3_open(db_path.c_str(), &db_) != SQLITE_OK) {
    std::string err = db_ ? sqlite3_errmsg(db_) : "unknown sqlite error";
    if (db_) {
      sqlite3_close(db_);
      db_ = nullptr;
    }
    throw std::runtime_error("Failed to open SQLite database '" + db_path +
                             "': " + err);
  }
  execSql("PRAGMA journal_mode=WAL;");
  execSql("PRAGMA foreign_keys=ON;");
  execSql("PRAGMA busy_timeout=5000;");
  runMigrations();
}

SqlitePersistenceStore::~SqlitePersistenceStore() {
  if (db_) {
    sqlite3_close(db_);
    db_ = nullptr;
  }
}

void SqlitePersistenceStore::execSql(const std::string &sql) {
  char *errmsg = nullptr;
  int rc = sqlite3_exec(db_, sql.c_str(), nullptr, nullptr, &errmsg);
  if (rc != SQLITE_OK) {
    std::string err = errmsg ? errmsg : "sqlite exec failed";
    sqlite3_free(errmsg);
    throw std::runtime_error(err);
  }
}

int SqlitePersistenceStore::getSchemaVersion() {
  std::lock_guard<std::mutex> lock(mutex_);
  StmtGuard sg;
  if (sqlite3_prepare_v2(
          db_, "SELECT COALESCE(MAX(version), 0) FROM schema_migrations;", -1,
          &sg.stmt, nullptr) != SQLITE_OK) {
    return 0;
  }
  if (sqlite3_step(sg.stmt) == SQLITE_ROW) {
    return sqlite3_column_int(sg.stmt, 0);
  }
  return 0;
}

bool SqlitePersistenceStore::isHealthy() {
  std::lock_guard<std::mutex> lock(mutex_);
  if (!db_) {
    return false;
  }
  StmtGuard sg;
  if (sqlite3_prepare_v2(db_, "SELECT 1;", -1, &sg.stmt, nullptr) != SQLITE_OK) {
    return false;
  }
  return sqlite3_step(sg.stmt) == SQLITE_ROW;
}

void SqlitePersistenceStore::runMigrations() {
  execSql(R"(
    CREATE TABLE IF NOT EXISTS schema_migrations (
      version INTEGER PRIMARY KEY,
      applied_at TEXT NOT NULL
    );
  )");

  int current = 0;
  {
    StmtGuard sg;
    if (sqlite3_prepare_v2(
            db_, "SELECT COALESCE(MAX(version), 0) FROM schema_migrations;", -1,
            &sg.stmt, nullptr) == SQLITE_OK) {
      if (sqlite3_step(sg.stmt) == SQLITE_ROW) {
        current = sqlite3_column_int(sg.stmt, 0);
      }
    }
  }

  if (current < 1) {
    execSql("BEGIN IMMEDIATE TRANSACTION;");
    try {
      execSql(R"(
        CREATE TABLE IF NOT EXISTS students (
          student_id TEXT PRIMARY KEY,
          name TEXT NOT NULL,
          email TEXT NOT NULL,
          target_syllabus_id TEXT NOT NULL,
          target_year INTEGER NOT NULL,
          availability_json TEXT NOT NULL,
          created_at TEXT NOT NULL,
          updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS knowledge_states (
          student_id TEXT NOT NULL,
          concept_id TEXT NOT NULL,
          alpha REAL NOT NULL,
          beta REAL NOT NULL,
          mastery REAL NOT NULL,
          uncertainty REAL NOT NULL,
          first_pass_completed INTEGER NOT NULL,
          learning_hours_spent REAL NOT NULL,
          revision_hours_spent REAL NOT NULL,
          learning_rate_known INTEGER NOT NULL,
          learning_rate_k REAL NOT NULL,
          target_mastery REAL NOT NULL,
          retention_stability_days REAL NOT NULL,
          days_since_last_retrieval REAL NOT NULL,
          current_retention REAL NOT NULL,
          last_retrieval_at TEXT NOT NULL,
          last_updated_at TEXT NOT NULL,
          assessment_count INTEGER NOT NULL,
          revision_count INTEGER NOT NULL,
          observations_json TEXT NOT NULL,
          PRIMARY KEY (student_id, concept_id),
          FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS assessments (
          assessment_id TEXT PRIMARY KEY,
          student_id TEXT NOT NULL,
          concept_id TEXT NOT NULL,
          marks_obtained REAL NOT NULL,
          max_marks REAL NOT NULL,
          total_questions INTEGER NOT NULL,
          independent_questions INTEGER NOT NULL,
          concept_coverage REAL NOT NULL,
          reliability REAL NOT NULL,
          assessment_type TEXT NOT NULL,
          timestamp TEXT NOT NULL,
          FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_assessments_student ON assessments(student_id, timestamp DESC);

        CREATE TABLE IF NOT EXISTS study_sessions (
          session_id TEXT PRIMARY KEY,
          student_id TEXT NOT NULL,
          task_id TEXT NOT NULL,
          concept_id TEXT NOT NULL,
          duration_hours REAL NOT NULL,
          completed INTEGER NOT NULL,
          self_reported_progress REAL NOT NULL,
          pre_mastery REAL NOT NULL,
          post_mastery REAL NOT NULL,
          session_type TEXT NOT NULL,
          timestamp TEXT NOT NULL,
          FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_sessions_student ON study_sessions(student_id, timestamp DESC);

        CREATE TABLE IF NOT EXISTS revisions (
          revision_id TEXT PRIMARY KEY,
          student_id TEXT NOT NULL,
          concept_id TEXT NOT NULL,
          duration_hours REAL NOT NULL,
          retrieval_score REAL NOT NULL,
          stability_before REAL NOT NULL,
          stability_after REAL NOT NULL,
          timestamp TEXT NOT NULL,
          FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_revisions_student ON revisions(student_id, timestamp DESC);

        CREATE TABLE IF NOT EXISTS schedules (
          schedule_id TEXT PRIMARY KEY,
          student_id TEXT NOT NULL,
          syllabus_id TEXT NOT NULL,
          version INTEGER NOT NULL,
          triggering_event TEXT NOT NULL,
          created_at TEXT NOT NULL,
          payload_json TEXT NOT NULL,
          UNIQUE (student_id, version),
          FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_schedules_student_ver ON schedules(student_id, version DESC);

        CREATE TABLE IF NOT EXISTS model_metadata (
          model_version TEXT PRIMARY KEY,
          dataset_version TEXT NOT NULL,
          checkpoint_path TEXT NOT NULL,
          input_dim INTEGER NOT NULL,
          val_rmse REAL NOT NULL,
          test_rmse REAL NOT NULL,
          recorded_at TEXT NOT NULL
        );
      )");

      StmtGuard ins;
      sqlite3_prepare_v2(
          db_, "INSERT INTO schema_migrations(version, applied_at) VALUES (1, ?);",
          -1, &ins.stmt, nullptr);
      std::string ts = nowIso();
      sqlite3_bind_text(ins.stmt, 1, ts.c_str(), -1, SQLITE_TRANSIENT);
      sqlite3_step(ins.stmt);
      execSql("COMMIT;");
    } catch (...) {
      sqlite3_exec(db_, "ROLLBACK;", nullptr, nullptr, nullptr);
      throw;
    }
  }
}

void SqlitePersistenceStore::upsertStudent(const StudentProfile &profile) {
  std::lock_guard<std::mutex> lock(mutex_);
  const std::string ts = nowIso();
  const std::string created = profile.created_at.empty() ? ts : profile.created_at;
  const std::string updated = profile.updated_at.empty() ? ts : profile.updated_at;
  const std::string avail_str = availabilityToJson(profile.availability).dump();

  StmtGuard sg;
  const char *sql = R"(
    INSERT INTO students(student_id, name, email, target_syllabus_id, target_year, availability_json, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(student_id) DO UPDATE SET
      name = excluded.name,
      email = excluded.email,
      target_syllabus_id = excluded.target_syllabus_id,
      target_year = excluded.target_year,
      availability_json = excluded.availability_json,
      updated_at = excluded.updated_at;
  )";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    throw std::runtime_error(sqlite3_errmsg(db_));
  }
  sqlite3_bind_text(sg.stmt, 1, profile.student_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 2, profile.name.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 3, profile.email.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 4, profile.target_syllabus_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_int(sg.stmt, 5, profile.target_year);
  sqlite3_bind_text(sg.stmt, 6, avail_str.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 7, created.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 8, updated.c_str(), -1, SQLITE_TRANSIENT);
  if (sqlite3_step(sg.stmt) != SQLITE_DONE) {
    throw std::runtime_error(sqlite3_errmsg(db_));
  }
}

std::optional<StudentProfile>
SqlitePersistenceStore::getStudent(const std::string &student_id) {
  std::lock_guard<std::mutex> lock(mutex_);
  StmtGuard sg;
  const char *sql =
      "SELECT student_id, name, email, target_syllabus_id, target_year, availability_json, created_at, updated_at "
      "FROM students WHERE student_id = ?;";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    return std::nullopt;
  }
  sqlite3_bind_text(sg.stmt, 1, student_id.c_str(), -1, SQLITE_TRANSIENT);
  if (sqlite3_step(sg.stmt) != SQLITE_ROW) {
    return std::nullopt;
  }
  StudentProfile p;
  p.student_id = colText(sg.stmt, 0);
  p.name = colText(sg.stmt, 1);
  p.email = colText(sg.stmt, 2);
  p.target_syllabus_id = colText(sg.stmt, 3);
  p.target_year = sqlite3_column_int(sg.stmt, 4);
  p.availability = availabilityFromJson(colText(sg.stmt, 5));
  p.created_at = colText(sg.stmt, 6);
  p.updated_at = colText(sg.stmt, 7);
  return p;
}

std::vector<StudentProfile> SqlitePersistenceStore::listStudents() {
  std::lock_guard<std::mutex> lock(mutex_);
  std::vector<StudentProfile> out;
  StmtGuard sg;
  const char *sql =
      "SELECT student_id, name, email, target_syllabus_id, target_year, availability_json, created_at, updated_at "
      "FROM students ORDER BY updated_at DESC;";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    return out;
  }
  while (sqlite3_step(sg.stmt) == SQLITE_ROW) {
    StudentProfile p;
    p.student_id = colText(sg.stmt, 0);
    p.name = colText(sg.stmt, 1);
    p.email = colText(sg.stmt, 2);
    p.target_syllabus_id = colText(sg.stmt, 3);
    p.target_year = sqlite3_column_int(sg.stmt, 4);
    p.availability = availabilityFromJson(colText(sg.stmt, 5));
    p.created_at = colText(sg.stmt, 6);
    p.updated_at = colText(sg.stmt, 7);
    out.push_back(std::move(p));
  }
  return out;
}

void SqlitePersistenceStore::upsertState(const ConceptKnowledgeState &state) {
  std::lock_guard<std::mutex> lock(mutex_);
  nlohmann::json obs_j = nlohmann::json::array();
  for (const auto &o : state.observations) {
    obs_j.push_back({{"cumulative_hours", o.cumulative_hours},
                     {"observed_mastery", o.observed_mastery},
                     {"weight", o.weight},
                     {"timestamp", o.timestamp}});
  }
  const std::string obs_str = obs_j.dump();
  const std::string updated =
      state.last_updated_at.empty() ? nowIso() : state.last_updated_at;

  StmtGuard sg;
  const char *sql = R"(
    INSERT INTO knowledge_states(
      student_id, concept_id, alpha, beta, mastery, uncertainty,
      first_pass_completed, learning_hours_spent, revision_hours_spent,
      learning_rate_known, learning_rate_k, target_mastery,
      retention_stability_days, days_since_last_retrieval, current_retention,
      last_retrieval_at, last_updated_at, assessment_count, revision_count, observations_json
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(student_id, concept_id) DO UPDATE SET
      alpha = excluded.alpha,
      beta = excluded.beta,
      mastery = excluded.mastery,
      uncertainty = excluded.uncertainty,
      first_pass_completed = excluded.first_pass_completed,
      learning_hours_spent = excluded.learning_hours_spent,
      revision_hours_spent = excluded.revision_hours_spent,
      learning_rate_known = excluded.learning_rate_known,
      learning_rate_k = excluded.learning_rate_k,
      target_mastery = excluded.target_mastery,
      retention_stability_days = excluded.retention_stability_days,
      days_since_last_retrieval = excluded.days_since_last_retrieval,
      current_retention = excluded.current_retention,
      last_retrieval_at = excluded.last_retrieval_at,
      last_updated_at = excluded.last_updated_at,
      assessment_count = excluded.assessment_count,
      revision_count = excluded.revision_count,
      observations_json = excluded.observations_json;
  )";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    throw std::runtime_error(sqlite3_errmsg(db_));
  }
  sqlite3_bind_text(sg.stmt, 1, state.student_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 2, state.concept_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_double(sg.stmt, 3, state.alpha);
  sqlite3_bind_double(sg.stmt, 4, state.beta);
  sqlite3_bind_double(sg.stmt, 5, state.mastery);
  sqlite3_bind_double(sg.stmt, 6, state.uncertainty);
  sqlite3_bind_int(sg.stmt, 7, state.first_pass_completed ? 1 : 0);
  sqlite3_bind_double(sg.stmt, 8, state.learning_hours_spent);
  sqlite3_bind_double(sg.stmt, 9, state.revision_hours_spent);
  sqlite3_bind_int(sg.stmt, 10, state.learning_rate_known ? 1 : 0);
  sqlite3_bind_double(sg.stmt, 11, state.learning_rate_k);
  sqlite3_bind_double(sg.stmt, 12, state.target_mastery);
  sqlite3_bind_double(sg.stmt, 13, state.retention_stability_days);
  sqlite3_bind_double(sg.stmt, 14, state.days_since_last_retrieval);
  sqlite3_bind_double(sg.stmt, 15, state.current_retention);
  sqlite3_bind_text(sg.stmt, 16, state.last_retrieval_at.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 17, updated.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_int(sg.stmt, 18, state.assessment_count);
  sqlite3_bind_int(sg.stmt, 19, state.revision_count);
  sqlite3_bind_text(sg.stmt, 20, obs_str.c_str(), -1, SQLITE_TRANSIENT);
  if (sqlite3_step(sg.stmt) != SQLITE_DONE) {
    throw std::runtime_error(sqlite3_errmsg(db_));
  }
}

std::optional<ConceptKnowledgeState>
SqlitePersistenceStore::getState(const std::string &student_id,
                                 const std::string &concept_id) {
  auto all = getAllStates(student_id);
  auto it = all.find(concept_id);
  if (it == all.end()) {
    return std::nullopt;
  }
  return it->second;
}

std::unordered_map<std::string, ConceptKnowledgeState>
SqlitePersistenceStore::getAllStates(const std::string &student_id) {
  std::lock_guard<std::mutex> lock(mutex_);
  std::unordered_map<std::string, ConceptKnowledgeState> out;
  StmtGuard sg;
  const char *sql = R"(
    SELECT student_id, concept_id, alpha, beta, mastery, uncertainty,
           first_pass_completed, learning_hours_spent, revision_hours_spent,
           learning_rate_known, learning_rate_k, target_mastery,
           retention_stability_days, days_since_last_retrieval, current_retention,
           last_retrieval_at, last_updated_at, assessment_count, revision_count, observations_json
    FROM knowledge_states WHERE student_id = ?;
  )";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    return out;
  }
  sqlite3_bind_text(sg.stmt, 1, student_id.c_str(), -1, SQLITE_TRANSIENT);
  while (sqlite3_step(sg.stmt) == SQLITE_ROW) {
    ConceptKnowledgeState st;
    st.student_id = colText(sg.stmt, 0);
    st.concept_id = colText(sg.stmt, 1);
    st.alpha = sqlite3_column_double(sg.stmt, 2);
    st.beta = sqlite3_column_double(sg.stmt, 3);
    st.mastery = sqlite3_column_double(sg.stmt, 4);
    st.uncertainty = sqlite3_column_double(sg.stmt, 5);
    st.first_pass_completed = sqlite3_column_int(sg.stmt, 6) != 0;
    st.learning_hours_spent = sqlite3_column_double(sg.stmt, 7);
    st.revision_hours_spent = sqlite3_column_double(sg.stmt, 8);
    st.learning_rate_known = sqlite3_column_int(sg.stmt, 9) != 0;
    st.learning_rate_k = sqlite3_column_double(sg.stmt, 10);
    st.target_mastery = sqlite3_column_double(sg.stmt, 11);
    st.retention_stability_days = sqlite3_column_double(sg.stmt, 12);
    st.days_since_last_retrieval = sqlite3_column_double(sg.stmt, 13);
    st.current_retention = sqlite3_column_double(sg.stmt, 14);
    st.last_retrieval_at = colText(sg.stmt, 15);
    st.last_updated_at = colText(sg.stmt, 16);
    st.assessment_count = sqlite3_column_int(sg.stmt, 17);
    st.revision_count = sqlite3_column_int(sg.stmt, 18);
    try {
      auto obs_j = nlohmann::json::parse(colText(sg.stmt, 19));
      if (obs_j.is_array()) {
        for (const auto &oj : obs_j) {
          st.observations.push_back({oj.value("cumulative_hours", 0.0),
                                     oj.value("observed_mastery", 0.5),
                                     oj.value("weight", 1.0),
                                     oj.value("timestamp", "")});
        }
      }
    } catch (...) {
    }
    out[st.concept_id] = std::move(st);
  }
  return out;
}

void SqlitePersistenceStore::addAssessment(const AssessmentRecord &record) {
  std::lock_guard<std::mutex> lock(mutex_);
  const std::string ts = record.timestamp.empty() ? nowIso() : record.timestamp;
  StmtGuard sg;
  const char *sql = R"(
    INSERT INTO assessments(
      assessment_id, student_id, concept_id, marks_obtained, max_marks,
      total_questions, independent_questions, concept_coverage, reliability, assessment_type, timestamp
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
  )";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    throw std::runtime_error(sqlite3_errmsg(db_));
  }
  sqlite3_bind_text(sg.stmt, 1, record.assessment_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 2, record.student_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 3, record.concept_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_double(sg.stmt, 4, record.marks_obtained);
  sqlite3_bind_double(sg.stmt, 5, record.max_marks);
  sqlite3_bind_int(sg.stmt, 6, record.total_questions);
  sqlite3_bind_int(sg.stmt, 7, record.independent_questions);
  sqlite3_bind_double(sg.stmt, 8, record.concept_coverage);
  sqlite3_bind_double(sg.stmt, 9, record.reliability);
  sqlite3_bind_text(sg.stmt, 10, record.assessment_type.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 11, ts.c_str(), -1, SQLITE_TRANSIENT);
  if (sqlite3_step(sg.stmt) != SQLITE_DONE) {
    throw std::runtime_error(sqlite3_errmsg(db_));
  }
}

std::vector<AssessmentRecord>
SqlitePersistenceStore::listAssessments(const std::string &student_id, int limit) {
  std::lock_guard<std::mutex> lock(mutex_);
  std::vector<AssessmentRecord> out;
  StmtGuard sg;
  const char *sql = R"(
    SELECT assessment_id, student_id, concept_id, marks_obtained, max_marks,
           total_questions, independent_questions, concept_coverage, reliability, assessment_type, timestamp
    FROM assessments WHERE student_id = ? ORDER BY rowid DESC LIMIT ?;
  )";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    return out;
  }
  sqlite3_bind_text(sg.stmt, 1, student_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_int(sg.stmt, 2, limit);
  while (sqlite3_step(sg.stmt) == SQLITE_ROW) {
    AssessmentRecord r;
    r.assessment_id = colText(sg.stmt, 0);
    r.student_id = colText(sg.stmt, 1);
    r.concept_id = colText(sg.stmt, 2);
    r.marks_obtained = sqlite3_column_double(sg.stmt, 3);
    r.max_marks = sqlite3_column_double(sg.stmt, 4);
    r.total_questions = sqlite3_column_int(sg.stmt, 5);
    r.independent_questions = sqlite3_column_int(sg.stmt, 6);
    r.concept_coverage = sqlite3_column_double(sg.stmt, 7);
    r.reliability = sqlite3_column_double(sg.stmt, 8);
    r.assessment_type = colText(sg.stmt, 9);
    r.timestamp = colText(sg.stmt, 10);
    out.push_back(std::move(r));
  }
  return out;
}

void SqlitePersistenceStore::addStudySession(const StudySessionRecord &record) {
  std::lock_guard<std::mutex> lock(mutex_);
  const std::string ts = record.timestamp.empty() ? nowIso() : record.timestamp;
  StmtGuard sg;
  const char *sql = R"(
    INSERT INTO study_sessions(
      session_id, student_id, task_id, concept_id, duration_hours,
      completed, self_reported_progress, pre_mastery, post_mastery, session_type, timestamp
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
  )";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    throw std::runtime_error(sqlite3_errmsg(db_));
  }
  sqlite3_bind_text(sg.stmt, 1, record.session_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 2, record.student_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 3, record.task_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 4, record.concept_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_double(sg.stmt, 5, record.duration_hours);
  sqlite3_bind_int(sg.stmt, 6, record.completed ? 1 : 0);
  sqlite3_bind_double(sg.stmt, 7, record.self_reported_progress);
  sqlite3_bind_double(sg.stmt, 8, record.pre_mastery);
  sqlite3_bind_double(sg.stmt, 9, record.post_mastery);
  sqlite3_bind_text(sg.stmt, 10, record.session_type.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 11, ts.c_str(), -1, SQLITE_TRANSIENT);
  if (sqlite3_step(sg.stmt) != SQLITE_DONE) {
    throw std::runtime_error(sqlite3_errmsg(db_));
  }
}

std::vector<StudySessionRecord>
SqlitePersistenceStore::listStudySessions(const std::string &student_id, int limit) {
  std::lock_guard<std::mutex> lock(mutex_);
  std::vector<StudySessionRecord> out;
  StmtGuard sg;
  const char *sql = R"(
    SELECT session_id, student_id, task_id, concept_id, duration_hours,
           completed, self_reported_progress, pre_mastery, post_mastery, session_type, timestamp
    FROM study_sessions WHERE student_id = ? ORDER BY rowid DESC LIMIT ?;
  )";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    return out;
  }
  sqlite3_bind_text(sg.stmt, 1, student_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_int(sg.stmt, 2, limit);
  while (sqlite3_step(sg.stmt) == SQLITE_ROW) {
    StudySessionRecord r;
    r.session_id = colText(sg.stmt, 0);
    r.student_id = colText(sg.stmt, 1);
    r.task_id = colText(sg.stmt, 2);
    r.concept_id = colText(sg.stmt, 3);
    r.duration_hours = sqlite3_column_double(sg.stmt, 4);
    r.completed = sqlite3_column_int(sg.stmt, 5) != 0;
    r.self_reported_progress = sqlite3_column_double(sg.stmt, 6);
    r.pre_mastery = sqlite3_column_double(sg.stmt, 7);
    r.post_mastery = sqlite3_column_double(sg.stmt, 8);
    r.session_type = colText(sg.stmt, 9);
    r.timestamp = colText(sg.stmt, 10);
    out.push_back(std::move(r));
  }
  return out;
}

void SqlitePersistenceStore::addRevision(const RevisionRecord &record) {
  std::lock_guard<std::mutex> lock(mutex_);
  const std::string ts = record.timestamp.empty() ? nowIso() : record.timestamp;
  StmtGuard sg;
  const char *sql = R"(
    INSERT INTO revisions(
      revision_id, student_id, concept_id, duration_hours, retrieval_score,
      stability_before, stability_after, timestamp
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
  )";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    throw std::runtime_error(sqlite3_errmsg(db_));
  }
  sqlite3_bind_text(sg.stmt, 1, record.revision_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 2, record.student_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 3, record.concept_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_double(sg.stmt, 4, record.duration_hours);
  sqlite3_bind_double(sg.stmt, 5, record.retrieval_score);
  sqlite3_bind_double(sg.stmt, 6, record.stability_before);
  sqlite3_bind_double(sg.stmt, 7, record.stability_after);
  sqlite3_bind_text(sg.stmt, 8, ts.c_str(), -1, SQLITE_TRANSIENT);
  if (sqlite3_step(sg.stmt) != SQLITE_DONE) {
    throw std::runtime_error(sqlite3_errmsg(db_));
  }
}

std::vector<RevisionRecord>
SqlitePersistenceStore::listRevisions(const std::string &student_id, int limit) {
  std::lock_guard<std::mutex> lock(mutex_);
  std::vector<RevisionRecord> out;
  StmtGuard sg;
  const char *sql = R"(
    SELECT revision_id, student_id, concept_id, duration_hours, retrieval_score,
           stability_before, stability_after, timestamp
    FROM revisions WHERE student_id = ? ORDER BY rowid DESC LIMIT ?;
  )";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    return out;
  }
  sqlite3_bind_text(sg.stmt, 1, student_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_int(sg.stmt, 2, limit);
  while (sqlite3_step(sg.stmt) == SQLITE_ROW) {
    RevisionRecord r;
    r.revision_id = colText(sg.stmt, 0);
    r.student_id = colText(sg.stmt, 1);
    r.concept_id = colText(sg.stmt, 2);
    r.duration_hours = sqlite3_column_double(sg.stmt, 3);
    r.retrieval_score = sqlite3_column_double(sg.stmt, 4);
    r.stability_before = sqlite3_column_double(sg.stmt, 5);
    r.stability_after = sqlite3_column_double(sg.stmt, 6);
    r.timestamp = colText(sg.stmt, 7);
    out.push_back(std::move(r));
  }
  return out;
}

void SqlitePersistenceStore::saveSchedule(const StudySchedule &schedule) {
  std::lock_guard<std::mutex> lock(mutex_);
  const std::string payload = scheduleToJson(schedule).dump();
  const std::string ts = schedule.created_at.empty() ? nowIso() : schedule.created_at;

  StmtGuard sg;
  const char *sql = R"(
    INSERT INTO schedules(schedule_id, student_id, syllabus_id, version, triggering_event, created_at, payload_json)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(schedule_id) DO UPDATE SET
      payload_json = excluded.payload_json;
  )";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    throw std::runtime_error(sqlite3_errmsg(db_));
  }
  sqlite3_bind_text(sg.stmt, 1, schedule.schedule_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 2, schedule.student_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 3, schedule.syllabus_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_int(sg.stmt, 4, schedule.version);
  sqlite3_bind_text(sg.stmt, 5, schedule.triggering_event.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 6, ts.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 7, payload.c_str(), -1, SQLITE_TRANSIENT);
  if (sqlite3_step(sg.stmt) != SQLITE_DONE) {
    throw std::runtime_error(sqlite3_errmsg(db_));
  }
}

std::optional<StudySchedule>
SqlitePersistenceStore::getLatestSchedule(const std::string &student_id) {
  std::lock_guard<std::mutex> lock(mutex_);
  StmtGuard sg;
  const char *sql =
      "SELECT payload_json FROM schedules WHERE student_id = ? ORDER BY version DESC LIMIT 1;";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    return std::nullopt;
  }
  sqlite3_bind_text(sg.stmt, 1, student_id.c_str(), -1, SQLITE_TRANSIENT);
  if (sqlite3_step(sg.stmt) != SQLITE_ROW) {
    return std::nullopt;
  }
  return scheduleFromJson(colText(sg.stmt, 0));
}

std::vector<StudySchedule>
SqlitePersistenceStore::listScheduleHistory(const std::string &student_id, int limit) {
  std::lock_guard<std::mutex> lock(mutex_);
  std::vector<StudySchedule> out;
  StmtGuard sg;
  const char *sql =
      "SELECT payload_json FROM schedules WHERE student_id = ? ORDER BY version DESC LIMIT ?;";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    return out;
  }
  sqlite3_bind_text(sg.stmt, 1, student_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_int(sg.stmt, 2, limit);
  while (sqlite3_step(sg.stmt) == SQLITE_ROW) {
    auto s = scheduleFromJson(colText(sg.stmt, 0));
    if (s.has_value()) {
      out.push_back(std::move(*s));
    }
  }
  return out;
}

bool SqlitePersistenceStore::updateSessionCompletion(const std::string &student_id,
                                                     int version,
                                                     const std::string &session_id,
                                                     bool completed) {
  std::lock_guard<std::mutex> lock(mutex_);
  std::string raw;
  {
    StmtGuard sg;
    const char *sql =
        "SELECT payload_json FROM schedules WHERE student_id = ? AND version = ?;";
    if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
      return false;
    }
    sqlite3_bind_text(sg.stmt, 1, student_id.c_str(), -1, SQLITE_TRANSIENT);
    sqlite3_bind_int(sg.stmt, 2, version);
    if (sqlite3_step(sg.stmt) != SQLITE_ROW) {
      return false;
    }
    raw = colText(sg.stmt, 0);
  }

  auto sched_opt = scheduleFromJson(raw);
  if (!sched_opt.has_value()) {
    return false;
  }

  bool found = false;
  for (auto &d : sched_opt->days) {
    for (auto &s : d.sessions) {
      if (s.session_id == session_id) {
        s.completed = completed;
        found = true;
      }
    }
  }
  if (!found) {
    return false;
  }

  const std::string updated_payload = scheduleToJson(*sched_opt).dump();
  StmtGuard upd;
  const char *usql =
      "UPDATE schedules SET payload_json = ? WHERE student_id = ? AND version = ?;";
  if (sqlite3_prepare_v2(db_, usql, -1, &upd.stmt, nullptr) != SQLITE_OK) {
    return false;
  }
  sqlite3_bind_text(upd.stmt, 1, updated_payload.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(upd.stmt, 2, student_id.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_int(upd.stmt, 3, version);
  return sqlite3_step(upd.stmt) == SQLITE_DONE;
}

void SqlitePersistenceStore::upsertModelMetadata(const ModelMetadataRecord &meta) {
  std::lock_guard<std::mutex> lock(mutex_);
  const std::string ts = meta.recorded_at.empty() ? nowIso() : meta.recorded_at;
  StmtGuard sg;
  const char *sql = R"(
    INSERT INTO model_metadata(model_version, dataset_version, checkpoint_path, input_dim, val_rmse, test_rmse, recorded_at)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(model_version) DO UPDATE SET
      dataset_version = excluded.dataset_version,
      checkpoint_path = excluded.checkpoint_path,
      input_dim = excluded.input_dim,
      val_rmse = excluded.val_rmse,
      test_rmse = excluded.test_rmse,
      recorded_at = excluded.recorded_at;
  )";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    throw std::runtime_error(sqlite3_errmsg(db_));
  }
  sqlite3_bind_text(sg.stmt, 1, meta.model_version.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 2, meta.dataset_version.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_text(sg.stmt, 3, meta.checkpoint_path.c_str(), -1, SQLITE_TRANSIENT);
  sqlite3_bind_int64(sg.stmt, 4, meta.input_dim);
  sqlite3_bind_double(sg.stmt, 5, meta.val_rmse);
  sqlite3_bind_double(sg.stmt, 6, meta.test_rmse);
  sqlite3_bind_text(sg.stmt, 7, ts.c_str(), -1, SQLITE_TRANSIENT);
  if (sqlite3_step(sg.stmt) != SQLITE_DONE) {
    throw std::runtime_error(sqlite3_errmsg(db_));
  }
}

std::optional<ModelMetadataRecord>
SqlitePersistenceStore::getLatestModelMetadata() {
  std::lock_guard<std::mutex> lock(mutex_);
  StmtGuard sg;
  const char *sql =
      "SELECT model_version, dataset_version, checkpoint_path, input_dim, val_rmse, test_rmse, recorded_at "
      "FROM model_metadata ORDER BY recorded_at DESC LIMIT 1;";
  if (sqlite3_prepare_v2(db_, sql, -1, &sg.stmt, nullptr) != SQLITE_OK) {
    return std::nullopt;
  }
  if (sqlite3_step(sg.stmt) != SQLITE_ROW) {
    return std::nullopt;
  }
  ModelMetadataRecord m;
  m.model_version = colText(sg.stmt, 0);
  m.dataset_version = colText(sg.stmt, 1);
  m.checkpoint_path = colText(sg.stmt, 2);
  m.input_dim = sqlite3_column_int64(sg.stmt, 3);
  m.val_rmse = sqlite3_column_double(sg.stmt, 4);
  m.test_rmse = sqlite3_column_double(sg.stmt, 5);
  m.recorded_at = colText(sg.stmt, 6);
  return m;
}

} // namespace studify::persistence
