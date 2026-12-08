#include "api_server.hpp"
#include <atomic>
#include <chrono>
#include <cmath>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <sstream>

namespace studify::api {

namespace fs = std::filesystem;

namespace {

constexpr size_t kMaxRequestBytes = 1024 * 1024; // 1 MiB
std::atomic<uint64_t> g_req_seq{1};
std::atomic<uint64_t> g_id_seq{1};

std::string nextReqId() {
  return "req-" + std::to_string(g_req_seq.fetch_add(1, std::memory_order_relaxed));
}

std::string nextRecordId(const std::string &prefix) {
  auto ms = std::chrono::duration_cast<std::chrono::milliseconds>(
                std::chrono::system_clock::now().time_since_epoch())
                .count();
  return prefix + "-" + std::to_string(ms) + "-" +
         std::to_string(g_id_seq.fetch_add(1, std::memory_order_relaxed));
}

std::string nowIso() {
  auto now = std::chrono::system_clock::now();
  std::time_t t = std::chrono::system_clock::to_time_t(now);
  std::tm tm{};
  gmtime_r(&t, &tm);
  std::ostringstream oss;
  oss << std::put_time(&tm, "%Y-%m-%dT%H:%M:%SZ");
  return oss.str();
}

crow::response jsonResponse(int code, const nlohmann::json &body,
                            const std::string &req_id) {
  crow::response res(code);
  res.set_header("Content-Type", "application/json");
  res.set_header("X-Request-Id", req_id);
  res.write(body.dump());
  return res;
}

crow::response errorResponse(int code, const std::string &err_code,
                             const std::string &message,
                             const std::string &req_id) {
  return jsonResponse(code,
                      {{"error",
                        {{"code", err_code},
                         {"message", message},
                         {"request_id", req_id}}}},
                      req_id);
}

bool parseJsonBody(const crow::request &req, nlohmann::json &out,
                   crow::response &err_res, const std::string &req_id) {
  if (req.body.size() > kMaxRequestBytes) {
    err_res = errorResponse(413, "PAYLOAD_TOO_LARGE",
                            "Request body exceeds 1 MiB limit.", req_id);
    return false;
  }
  if (req.body.empty()) {
    out = nlohmann::json::object();
    return true;
  }
  try {
    out = nlohmann::json::parse(req.body);
    if (!out.is_object()) {
      err_res = errorResponse(400, "INVALID_JSON",
                              "Expected a JSON object body.", req_id);
      return false;
    }
    return true;
  } catch (const std::exception &ex) {
    err_res = errorResponse(400, "INVALID_JSON",
                            std::string("Malformed JSON: ") + ex.what(), req_id);
    return false;
  }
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

void applyAvailabilityJson(const nlohmann::json &j, AvailabilityConfig &a) {
  if (j.contains("planning_days") && j["planning_days"].is_number_integer()) {
    a.planning_days = std::clamp(j["planning_days"].get<int>(), 1, 365);
  }
  if (j.contains("default_daily_hours") && j["default_daily_hours"].is_number()) {
    a.default_daily_hours =
        std::clamp(j["default_daily_hours"].get<double>(), 0.5, 16.0);
  }
  if (j.contains("off_days_per_week") && j["off_days_per_week"].is_number_integer()) {
    a.off_days_per_week = std::clamp(j["off_days_per_week"].get<int>(), 0, 6);
  }
  if (j.contains("min_session_hours") && j["min_session_hours"].is_number()) {
    a.min_session_hours =
        std::clamp(j["min_session_hours"].get<double>(), 0.25, 4.0);
  }
  if (j.contains("max_session_hours") && j["max_session_hours"].is_number()) {
    a.max_session_hours = std::clamp(j["max_session_hours"].get<double>(),
                                     a.min_session_hours, 6.0);
  }
  if (j.contains("break_hours") && j["break_hours"].is_number()) {
    a.break_hours = std::clamp(j["break_hours"].get<double>(), 0.0, 2.0);
  }
  if (j.contains("start_date") && j["start_date"].is_string()) {
    a.start_date = j["start_date"].get<std::string>();
  }
  if (j.contains("subject_deadlines_days") &&
      j["subject_deadlines_days"].is_object()) {
    a.subject_deadlines_days.clear();
    for (auto &[k, v] : j["subject_deadlines_days"].items()) {
      if (v.is_number()) {
        a.subject_deadlines_days[k] = std::max(1.0, v.get<double>());
      }
    }
  }
  if (j.contains("custom_days") && j["custom_days"].is_array()) {
    a.custom_days.clear();
    for (const auto &dj : j["custom_days"]) {
      DayAvailability d;
      d.day_offset = dj.value("day_offset", 0);
      d.date = dj.value("date", "");
      d.is_rest_day = dj.value("is_rest_day", false);
      d.max_hours = std::clamp(dj.value("max_hours", a.default_daily_hours), 0.0, 16.0);
      if (dj.contains("windows") && dj["windows"].is_array()) {
        for (const auto &wj : dj["windows"]) {
          d.windows.push_back(
              {wj.value("start_minute", 1020), wj.value("end_minute", 1200)});
        }
      }
      a.custom_days.push_back(std::move(d));
    }
  }
}

nlohmann::json studentToJson(const StudentProfile &p) {
  return {
      {"student_id", p.student_id},
      {"name", p.name},
      {"email", p.email},
      {"target_syllabus_id", p.target_syllabus_id},
      {"target_year", p.target_year},
      {"availability", availabilityToJson(p.availability)},
      {"created_at", p.created_at},
      {"updated_at", p.updated_at},
  };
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
                        {"normalized_priority_importance", ca.normalized_priority_importance},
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

nlohmann::json knowledgeStateToJson(const ConceptKnowledgeState &st) {
  return {
      {"student_id", st.student_id},
      {"concept_id", st.concept_id},
      {"alpha", st.alpha},
      {"beta", st.beta},
      {"mastery", st.mastery},
      {"uncertainty", st.uncertainty},
      {"first_pass_completed", st.first_pass_completed},
      {"learning_hours_spent", st.learning_hours_spent},
      {"revision_hours_spent", st.revision_hours_spent},
      {"learning_rate_known", st.learning_rate_known},
      {"learning_rate_k", st.learning_rate_k},
      {"target_mastery", st.target_mastery},
      {"retention_stability_days", st.retention_stability_days},
      {"days_since_last_retrieval", st.days_since_last_retrieval},
      {"current_retention", st.current_retention},
      {"last_retrieval_at", st.last_retrieval_at},
      {"last_updated_at", st.last_updated_at},
      {"assessment_count", st.assessment_count},
      {"revision_count", st.revision_count},
  };
}

std::string interpretSimilarity(float score) {
  if (score >= 0.85f) {
    return "High semantic/lexical overlap with the reference answer.";
  }
  if (score >= 0.60f) {
    return "Moderate overlap; key concepts appear aligned with partial differences.";
  }
  if (score >= 0.35f) {
    return "Low-to-moderate overlap; substantial phrasing or concept gaps detected.";
  }
  return "Low similarity; student response diverges strongly from the reference answer.";
}

SyllabusDef parseInlineSyllabusJson(const nlohmann::json &j) {
  SyllabusDef syl;
  syl.id = j.value("id", "custom-blueprint");
  syl.name = j.value("name", "Uploaded School Blueprint");
  syl.board = j.value("board", "School Blueprint");
  syl.grade_class = j.value("grade_class", j.value("class", 11));
  syl.academic_year = j.value("academic_year", "2026-27");

  if (!j.contains("subjects") || !j["subjects"].is_array() || j["subjects"].empty()) {
    throw std::runtime_error("custom_syllabus must contain a non-empty subjects array.");
  }

  for (size_t si = 0; si < j["subjects"].size(); ++si) {
    const auto &sj = j["subjects"][si];
    SubjectDef sub;
    sub.id = sj.value("id", syl.id + "-sub-" + std::to_string(si + 1));
    sub.name = sj.value("name", "Subject " + std::to_string(si + 1));
    sub.canonical_subject = sj.value("canonical_subject", sub.name);
    if (sj.contains("total_marks") && sj["total_marks"].is_number()) {
      sub.total_marks = sj["total_marks"].get<double>();
    }

    if (sj.contains("chapters") && sj["chapters"].is_array()) {
      for (size_t ci = 0; ci < sj["chapters"].size(); ++ci) {
        const auto &cj = sj["chapters"][ci];
        ChapterDef ch;
        ch.id = cj.value("id", sub.id + "-ch-" + std::to_string(ci + 1));
        ch.name = cj.value("name", "Chapter " + std::to_string(ci + 1));
        ch.chapter_number = cj.value("chapter_number", std::to_string(ci + 1));
        ch.component_type = cj.value("component_type", "theory");
        double ch_imp = cj.value("derived_importance", cj.value("importance", cj.value("weightage", 0.5)));
        if (ch_imp > 1.0 && ch_imp <= 100.0) {
          ch_imp /= 100.0;
        }
        ch.derived_importance = std::clamp(ch_imp, 0.05, 1.0);
        ch.verified_importance = ch.derived_importance;

        auto addTopicsFromArray = [&](const nlohmann::json &topics_arr) {
          for (size_t ti = 0; ti < topics_arr.size(); ++ti) {
            const auto &tj = topics_arr[ti];
            TopicDef tp;
            tp.id = tj.value("id", ch.id + "-tp-" + std::to_string(ti + 1));
            tp.name = tj.value("name", ch.name);
            tp.component_type = tj.value("component_type", ch.component_type);
            if (tj.contains("concepts") && tj["concepts"].is_array()) {
              for (size_t coi = 0; coi < tj["concepts"].size(); ++coi) {
                const auto &coj = tj["concepts"][coi];
                ConceptDef co;
                if (coj.is_string()) {
                  co.id = tp.id + "-co-" + std::to_string(coi + 1);
                  co.name = coj.get<std::string>();
                  co.effective_importance = ch.derived_importance;
                } else {
                  co.id = coj.value("id", tp.id + "-co-" + std::to_string(coi + 1));
                  co.name = coj.value("name", "Concept " + std::to_string(coi + 1));
                  co.component_type = coj.value("component_type", tp.component_type);
                  if (coj.contains("prerequisites") && coj["prerequisites"].is_array()) {
                    for (const auto &pr : coj["prerequisites"]) {
                      if (pr.is_string()) co.prerequisites.push_back(pr.get<std::string>());
                    }
                  }
                  double c_imp = coj.value("effective_importance", coj.value("importance", ch.derived_importance));
                  if (c_imp > 1.0 && c_imp <= 100.0) c_imp /= 100.0;
                  co.effective_importance = std::clamp(c_imp, 0.05, 1.0);
                }
                tp.concepts.push_back(std::move(co));
              }
            }
            if (tp.concepts.empty()) {
              ConceptDef co;
              co.id = tp.id + "-core";
              co.name = tp.name;
              co.effective_importance = ch.derived_importance;
              tp.concepts.push_back(std::move(co));
            }
            ch.topics.push_back(std::move(tp));
          }
        };

        if (cj.contains("topics") && cj["topics"].is_array() && !cj["topics"].empty()) {
          addTopicsFromArray(cj["topics"]);
        } else if (cj.contains("concepts") && cj["concepts"].is_array() && !cj["concepts"].empty()) {
          nlohmann::json synthetic_topics = nlohmann::json::array({
              {{"id", ch.id + "-tp-1"}, {"name", ch.name}, {"concepts", cj["concepts"]}},
          });
          addTopicsFromArray(synthetic_topics);
        } else {
          TopicDef tp;
          tp.id = ch.id + "-tp-1";
          tp.name = ch.name;
          ConceptDef co;
          co.id = ch.id + "-core";
          co.name = ch.name;
          co.effective_importance = ch.derived_importance;
          tp.concepts.push_back(std::move(co));
          ch.topics.push_back(std::move(tp));
        }

        sub.chapters.push_back(std::move(ch));
      }
    }
    if (!sub.chapters.empty()) {
      syl.subjects.push_back(std::move(sub));
    }
  }

  if (syl.subjects.empty()) {
    throw std::runtime_error("custom_syllabus has no chapters.");
  }
  return syl;
}

std::unordered_map<std::string, ConceptKnowledgeState>
parseKnowledgeStatesJson(const nlohmann::json &j, const std::string &student_id) {
  std::unordered_map<std::string, ConceptKnowledgeState> out;
  auto parseItem = [&](const nlohmann::json &item) {
    if (!item.is_object()) return;
    std::string cid = item.value("concept_id", "");
    if (cid.empty()) return;
    ConceptKnowledgeState st;
    st.student_id = student_id;
    st.concept_id = cid;
    st.alpha = std::max(0.1, item.value("alpha", 1.0));
    st.beta = std::max(0.1, item.value("beta", 1.0));
    st.mastery = std::clamp(item.value("mastery", st.alpha / (st.alpha + st.beta)), 0.0, 1.0);
    st.uncertainty = item.value("uncertainty", SchedulingEngine::computeUncertainty(st.alpha, st.beta));
    st.first_pass_completed = item.value("first_pass_completed", false);
    st.learning_hours_spent = std::max(0.0, item.value("learning_hours_spent", 0.0));
    st.revision_hours_spent = std::max(0.0, item.value("revision_hours_spent", 0.0));
    st.learning_rate_known = item.value("learning_rate_known", false);
    st.learning_rate_k = std::clamp(item.value("learning_rate_k", 0.18), 0.03, 1.50);
    st.target_mastery = std::clamp(item.value("target_mastery", 0.85), 0.1, 0.98);
    st.retention_stability_days = std::clamp(item.value("retention_stability_days", 5.0), 1.0, 120.0);
    st.days_since_last_retrieval = std::max(0.0, item.value("days_since_last_retrieval", 0.0));
    st.current_retention = std::clamp(item.value("current_retention", 1.0), 0.0, 1.0);
    st.assessment_count = std::max(0, item.value("assessment_count", 0));
    st.revision_count = std::max(0, item.value("revision_count", 0));
    if (item.contains("observations") && item["observations"].is_array()) {
      for (const auto &oj : item["observations"]) {
        st.observations.push_back({oj.value("cumulative_hours", 0.0),
                                   oj.value("observed_mastery", 0.5),
                                   oj.value("weight", 1.0),
                                   oj.value("timestamp", "")});
      }
    }
    out[cid] = std::move(st);
  };

  if (j.is_array()) {
    for (const auto &item : j) parseItem(item);
  } else if (j.is_object()) {
    for (auto &[k, item] : j.items()) {
      if (item.is_object() && !item.contains("concept_id")) {
        auto copy = item;
        copy["concept_id"] = k;
        parseItem(copy);
      } else {
        parseItem(item);
      }
    }
  }
  return out;
}

std::optional<StudySchedule> parseInlineScheduleJson(const nlohmann::json &j) {
  if (!j.is_object()) return std::nullopt;
  try {
    StudySchedule s;
    s.schedule_id = j.value("schedule_id", "inline-prev");
    s.student_id = j.value("student_id", "student-default");
    s.syllabus_id = j.value("syllabus_id", "jee");
    s.version = j.value("version", 1);
    if (j.contains("days") && j["days"].is_array()) {
      for (const auto &dj : j["days"]) {
        ScheduleDay d;
        d.day_number = dj.value("day_number", 1);
        d.day_index = dj.value("day_index", d.day_number - 1);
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
            x.day_index = xj.value("day_index", d.day_index);
            x.date = xj.value("date", d.date);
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

StudifyApiController::StudifyApiController(
    std::shared_ptr<SyllabusRegistry> syllabi,
    std::shared_ptr<SchedulingEngine> engine,
    std::shared_ptr<persistence::SqlitePersistenceStore> store,
    std::shared_ptr<AnnServiceState> ann)
    : syllabi_(std::move(syllabi)),
      engine_(std::move(engine)),
      store_(std::move(store)),
      ann_(std::move(ann)) {}

bool StudifyApiController::loadAnnCheckpoint(
    AnnServiceState &ann,
    const std::string &checkpoint_path,
    persistence::ModelMetadataRepository *meta_repo) {
  std::lock_guard<std::mutex> lock(ann.infer_mutex);
  ann.ready = false;
  ann.checkpoint_path = checkpoint_path;

  if (checkpoint_path.empty() || !fs::exists(checkpoint_path)) {
    return false;
  }

  // Peek meta JSON if available to get input_dim and metrics
  int64_t expected_dim = grader::kNumFeatures;
  const std::string meta_path = checkpoint_path + ".meta.json";
  if (fs::exists(meta_path)) {
    try {
      std::ifstream mf(meta_path);
      nlohmann::json mj = nlohmann::json::parse(mf);
      ann.training_report = mj;
      ann.model_version = mj.value("model_version", "studify-asag-ann-v2.0");
      ann.feature_version = mj.value("feature_version", 2);
      if (mj.contains("architecture") && mj["architecture"].is_object()) {
        expected_dim = mj["architecture"].value("input_dim", grader::kNumFeatures);
      }
    } catch (...) {
    }
  }

  ann.model = grader::AnswerGraderNet(expected_dim, 64);
  float lr = 0.0f;
  grader::CheckpointHeader hdr;
  if (!grader::loadGraderBinary(ann.model, checkpoint_path, lr, &hdr)) {
    return false;
  }

  ann.model->to(ann.device);
  ann.model->eval();
  ann.input_dim = hdr.input_dim;
  ann.feature_version = hdr.feature_version;
  ann.last_lr = lr;
  ann.val_loss = hdr.val_loss;
  if (ann.model_version == "unloaded") {
    ann.model_version = "studify-asag-ann-v" + std::to_string(hdr.model_version);
  }
  ann.ready = true;

  if (meta_repo && ann.training_report.is_object()) {
    persistence::ModelMetadataRecord rec;
    rec.model_version = ann.model_version;
    rec.dataset_version =
        ann.training_report.value("dataset_version", "MohlerASAG-raw-dedup-v1");
    rec.checkpoint_path = checkpoint_path;
    rec.input_dim = ann.input_dim;
    if (ann.training_report.contains("metrics")) {
      const auto &m = ann.training_report["metrics"];
      if (m.contains("validation"))
        rec.val_rmse = m["validation"].value("rmse_0_1", 0.0);
      if (m.contains("test"))
        rec.test_rmse = m["test"].value("rmse_0_1", 0.0);
    }
    rec.recorded_at = nowIso();
    meta_repo->upsertModelMetadata(rec);
  }

  return true;
}

StudentProfile StudifyApiController::getOrCreateStudent(const std::string &student_id) {
  auto existing = store_->getStudent(student_id);
  if (existing.has_value()) {
    return *existing;
  }
  StudentProfile p;
  p.student_id = student_id;
  p.created_at = nowIso();
  p.updated_at = p.created_at;
  store_->upsertStudent(p);
  return p;
}

nlohmann::json StudifyApiController::buildOpenApiSpec() const {
  return {
      {"openapi", "3.0.3"},
      {"info",
       {{"title", "Project Studify C++ Backend API"},
        {"version", "2.0.0"},
        {"description",
         "Crow C++ REST API for LibTorch ANN answer similarity, mathematical adaptive study scheduling, and SQLite local persistence."}}},
      {"servers", nlohmann::json::array({{{"url", "http://127.0.0.1:8080"}}})},
      {"paths",
       {{"/api/v1/health", {{"get", {{"summary", "Server, ANN, and scheduling engine health"}}}}},
        {"/api/v1/info", {{"get", {{"summary", "Backend capabilities and version info"}}}}},
        {"/api/v1/answers/status", {{"get", {{"summary", "ANN model readiness and metrics"}}}}},
        {"/api/v1/answers/compare", {{"post", {{"summary", "Compare reference and student answers using trained LibTorch ANN"}}}}},
        {"/api/v1/syllabi", {{"get", {{"summary", "List loaded canonical syllabi and composite tracks"}}}}},
        {"/api/v1/syllabi/{id}", {{"get", {{"summary", "Inspect syllabus hierarchy and DAG order"}}}}},
        {"/api/v1/schedules/generate", {{"post", {{"summary", "Generate new schedule via two-stage mathematical engine"}}}}},
        {"/api/v1/schedules/recalculate", {{"post", {{"summary", "Recalculate future schedule preserving completed sessions"}}}}},
        {"/api/v1/schedules/current", {{"get", {{"summary", "Get latest persisted schedule"}}}}},
        {"/api/v1/schedules/history", {{"get", {{"summary", "Get persisted schedule version history"}}}}},
        {"/api/v1/schedules/validate", {{"post", {{"summary", "Validate schedule against hard constraints"}}}}},
        {"/api/v1/schedules/sessions/toggle", {{"post", {{"summary", "Toggle completion of a scheduled session"}}}}},
        {"/api/v1/students", {{"get", {{"summary", "List students"}}}, {"post", {{"summary", "Create or update student profile"}}}}},
        {"/api/v1/students/{id}", {{"get", {{"summary", "Get student profile"}}}}},
        {"/api/v1/students/{id}/availability", {{"put", {{"summary", "Update student availability configuration"}}}}},
        {"/api/v1/students/{id}/assessments", {{"post", {{"summary", "Submit assessment evidence and recalibrate schedule"}}}}},
        {"/api/v1/students/{id}/sessions", {{"post", {{"summary", "Record completed study session"}}}}},
        {"/api/v1/students/{id}/revisions", {{"post", {{"summary", "Record revision retrieval session"}}}}},
        {"/api/v1/students/{id}/knowledge-state", {{"get", {{"summary", "Get concept-level mastery, uncertainty, learning rate, retention"}}}}},
        {"/api/v1/students/{id}/progress", {{"get", {{"summary", "Get aggregated subject/chapter/concept progress summary"}}}}}}},
  };
}

void StudifyApiController::registerRoutes(StudifyApp &app) {
  // Catch-all OPTIONS preflight
  CROW_ROUTE(app, "/<path>")
      .methods(crow::HTTPMethod::OPTIONS)([](const crow::request &, std::string) {
        crow::response res(204);
        return res;
      });

  // --------------------------------------------------------------------------
  // System Endpoints
  // --------------------------------------------------------------------------
  CROW_ROUTE(app, "/api/v1/health")
      .methods(crow::HTTPMethod::GET)([this](const crow::request &) {
        const std::string req_id = nextReqId();
        bool ann_ok = false;
        std::string model_ver;
        {
          std::lock_guard<std::mutex> lock(ann_->infer_mutex);
          ann_ok = ann_->ready;
          model_ver = ann_->model_version;
        }
        bool db_ok = store_->isHealthy();
        auto syl_count = syllabi_->listSummaries().size();
        bool sched_ok = (syl_count > 0);

        return jsonResponse(
            200,
            {{"status", (db_ok && sched_ok) ? "healthy" : "degraded"},
             {"server_ready", true},
             {"ann_ready", ann_ok},
             {"ann_model_version", model_ver},
             {"scheduling_engine_ready", sched_ok},
             {"database_ready", db_ok},
             {"syllabi_loaded", syl_count},
             {"schema_version", store_->getSchemaVersion()},
             {"version", "2.0.0"},
             {"engine", "Crow C++20 + LibTorch + SQLite"}},
            req_id);
      });

  CROW_ROUTE(app, "/api/v1/info")
      .methods(crow::HTTPMethod::GET)([this](const crow::request &) {
        const std::string req_id = nextReqId();
        nlohmann::json ann_info;
        {
          std::lock_guard<std::mutex> lock(ann_->infer_mutex);
          ann_info = {{"ready", ann_->ready},
                      {"model_version", ann_->model_version},
                      {"input_dim", ann_->input_dim},
                      {"feature_version", ann_->feature_version},
                      {"checkpoint_path", ann_->checkpoint_path}};
        }
        return jsonResponse(
            200,
            {{"name", "Project Studify C++ Backend"},
             {"version", "2.0.0"},
             {"http_framework", "Crow C++"},
             {"ml_runtime", "LibTorch C++ Frontend"},
             {"persistence", "SQLite (Repository-abstracted, Oracle-ready)"},
             {"ann", ann_info},
             {"syllabi_count", syllabi_->listSummaries().size()},
             {"capabilities",
              {"answer_similarity_ann", "adaptive_mathematical_scheduling",
               "beta_mastery_estimation", "learning_curve_regression",
               "retention_spacing", "event_driven_recalibration"}}},
            req_id);
      });

  CROW_ROUTE(app, "/api/v1/openapi.json")
      .methods(crow::HTTPMethod::GET)([this](const crow::request &) {
        return jsonResponse(200, buildOpenApiSpec(), nextReqId());
      });

  // --------------------------------------------------------------------------
  // ANN Answer Comparison Endpoints
  // --------------------------------------------------------------------------
  CROW_ROUTE(app, "/api/v1/answers/status")
      .methods(crow::HTTPMethod::GET)([this](const crow::request &) {
        const std::string req_id = nextReqId();
        std::lock_guard<std::mutex> lock(ann_->infer_mutex);
        return jsonResponse(
            200,
            {{"ready", ann_->ready},
             {"status", ann_->ready ? "ready" : "not_ready"},
             {"model_version", ann_->model_version},
             {"checkpoint_path", ann_->checkpoint_path},
             {"input_dim", ann_->input_dim},
             {"feature_version", ann_->feature_version},
             {"val_loss", ann_->val_loss},
             {"training_report", ann_->training_report}},
            req_id);
      });

  CROW_ROUTE(app, "/api/v1/answers/compare")
      .methods(crow::HTTPMethod::POST)([this](const crow::request &req) {
        const std::string req_id = nextReqId();
        nlohmann::json body;
        crow::response err_res;
        if (!parseJsonBody(req, body, err_res, req_id)) {
          return err_res;
        }

        if (!body.contains("reference_answer") ||
            !body.contains("student_answer") ||
            !body["reference_answer"].is_string() ||
            !body["student_answer"].is_string()) {
          return errorResponse(
              400, "INVALID_INPUT",
              "Expected JSON strings for reference_answer and student_answer.",
              req_id);
        }

        const std::string ref_ans = body["reference_answer"].get<std::string>();
        const std::string stu_ans = body["student_answer"].get<std::string>();

        std::lock_guard<std::mutex> lock(ann_->infer_mutex);
        if (!ann_->ready) {
          return errorResponse(
              503, "MODEL_NOT_READY",
              "Trained LibTorch ANN checkpoint is not loaded. Run studify-train first.",
              req_id);
        }

        auto res = grader::inferSimilarity(ann_->model, ref_ans, stu_ans,
                                           ann_->feature_version, ann_->device);
        if (!res.ok) {
          int http_code = (res.error_code == "INFERENCE_ERROR" ||
                           res.error_code == "NON_FINITE_OUTPUT")
                              ? 500
                              : 400;
          return errorResponse(http_code, res.error_code, res.error_message,
                               req_id);
        }

        double sim = static_cast<double>(res.similarity);
        double norm_100 = std::round(sim * 10000.0) / 100.0;
        return jsonResponse(
            200,
            {{"status", "ok"},
             {"similarity_score", sim},
             {"normalized_score", norm_100},
             {"interpretation", interpretSimilarity(res.similarity)},
             {"limitation_notice",
              "Similarity reflects lexical and structural alignment against the reference answer. A high similarity score does not independently prove factual correctness."},
             {"model_version", ann_->model_version},
             {"feature_version", ann_->feature_version}},
            req_id);
      });

  // --------------------------------------------------------------------------
  // Syllabus Endpoints
  // --------------------------------------------------------------------------
  CROW_ROUTE(app, "/api/v1/syllabi")
      .methods(crow::HTTPMethod::GET)([this](const crow::request &) {
        const std::string req_id = nextReqId();
        nlohmann::json arr = nlohmann::json::array();
        for (const auto &s : syllabi_->listSummaries()) {
          arr.push_back({{"id", s.id},
                         {"name", s.name},
                         {"board", s.board},
                         {"class", s.grade_class},
                         {"academic_year", s.academic_year},
                         {"subject_count", s.subject_count},
                         {"chapter_count", s.chapter_count},
                         {"topic_count", s.topic_count},
                         {"concept_count", s.concept_count},
                         {"dag_valid", s.dag_valid}});
        }
        return jsonResponse(200, {{"syllabi", arr}, {"count", arr.size()}}, req_id);
      });

  CROW_ROUTE(app, "/api/v1/syllabi/<string>")
      .methods(crow::HTTPMethod::GET)([this](const crow::request &,
                                             const std::string &id) {
        const std::string req_id = nextReqId();
        const auto *syl = syllabi_->getSyllabus(id);
        if (!syl) {
          return errorResponse(404, "SYLLABUS_NOT_FOUND",
                               "Syllabus not found: " + id, req_id);
        }

        nlohmann::json subs = nlohmann::json::array();
        for (const auto &sub : syl->subjects) {
          nlohmann::json chs = nlohmann::json::array();
          for (const auto &ch : sub.chapters) {
            nlohmann::json tps = nlohmann::json::array();
            for (const auto &tp : ch.topics) {
              nlohmann::json cos = nlohmann::json::array();
              for (const auto &co : tp.concepts) {
                cos.push_back({{"id", co.id},
                               {"name", co.name},
                               {"component_type", co.component_type},
                               {"prerequisites", co.prerequisites},
                               {"learning_objectives", co.learning_objectives},
                               {"effective_importance", co.effective_importance}});
              }
              tps.push_back({{"id", tp.id},
                             {"name", tp.name},
                             {"component_type", tp.component_type},
                             {"concepts", cos}});
            }
            chs.push_back({{"id", ch.id},
                           {"name", ch.name},
                           {"chapter_number", ch.chapter_number},
                           {"component_type", ch.component_type},
                           {"derived_importance", ch.derived_importance},
                           {"topics", tps}});
          }
          subs.push_back({{"id", sub.id},
                          {"name", sub.name},
                          {"canonical_subject", sub.canonical_subject},
                          {"subject_code", sub.subject_code},
                          {"chapters", chs}});
        }

        std::vector<std::string> topo;
        bool dag_ok = SyllabusRegistry::validateDAG(*syl, &topo);

        return jsonResponse(200,
                            {{"id", syl->id},
                             {"name", syl->name},
                             {"board", syl->board},
                             {"class", syl->grade_class},
                             {"academic_year", syl->academic_year},
                             {"dag_valid", dag_ok},
                             {"topological_order", topo},
                             {"subjects", subs}},
                            req_id);
      });

  // --------------------------------------------------------------------------
  // Scheduling Endpoints (supports both SQLite persistence and stateless Supabase mode)
  // --------------------------------------------------------------------------
  auto resolveRequestRegistry = [this](const nlohmann::json &body,
                                       std::string &syllabus_id,
                                       std::shared_ptr<SyllabusRegistry> &out_reg,
                                       std::string &out_err) -> bool {
    out_reg = syllabi_;
    if (body.contains("custom_syllabus") && body["custom_syllabus"].is_object()) {
      try {
        SyllabusDef custom = parseInlineSyllabusJson(body["custom_syllabus"]);
        if (body.contains("subject_filter") && body["subject_filter"].is_array()) {
          auto filters = body["subject_filter"].get<std::vector<std::string>>();
          custom = SyllabusRegistry::filterSyllabusSubjects(custom, filters);
        }
        auto temp_reg = std::make_shared<SyllabusRegistry>();
        if (!temp_reg->registerSyllabus(std::move(custom), &out_err)) {
          return false;
        }
        syllabus_id = temp_reg->listSummaries().front().id;
        out_reg = temp_reg;
        return true;
      } catch (const std::exception &ex) {
        out_err = ex.what();
        return false;
      }
    }

    const SyllabusDef *base = syllabi_->getSyllabus(syllabus_id);
    if (!base) {
      out_err = "Requested syllabus_id does not exist: " + syllabus_id;
      return false;
    }
    if (body.contains("subject_filter") && body["subject_filter"].is_array()) {
      auto filters = body["subject_filter"].get<std::vector<std::string>>();
      if (!filters.empty()) {
        SyllabusDef filtered = SyllabusRegistry::filterSyllabusSubjects(*base, filters);
        auto temp_reg = std::make_shared<SyllabusRegistry>();
        if (!temp_reg->registerSyllabus(std::move(filtered), &out_err)) {
          return false;
        }
        out_reg = temp_reg;
      }
    }
    return true;
  };

  CROW_ROUTE(app, "/api/v1/schedules/generate")
      .methods(crow::HTTPMethod::POST)([this, resolveRequestRegistry](const crow::request &req) {
        const std::string req_id = nextReqId();
        nlohmann::json body;
        crow::response err_res;
        if (!parseJsonBody(req, body, err_res, req_id)) {
          return err_res;
        }

        const bool persist_local = body.value("persist_local", true);
        std::string student_id = body.value("student_id", "student-default");
        StudentProfile profile = persist_local
                                     ? getOrCreateStudent(student_id)
                                     : StudentProfile{student_id};

        if (body.contains("syllabus_id") && body["syllabus_id"].is_string()) {
          profile.target_syllabus_id = body["syllabus_id"].get<std::string>();
        }
        std::shared_ptr<SyllabusRegistry> active_reg;
        std::string syl_err;
        if (!resolveRequestRegistry(body, profile.target_syllabus_id, active_reg, syl_err)) {
          return errorResponse(400, "UNKNOWN_SYLLABUS", syl_err, req_id);
        }
        if (body.contains("availability") && body["availability"].is_object()) {
          applyAvailabilityJson(body["availability"], profile.availability);
        } else {
          if (body.contains("planning_days") && body["planning_days"].is_number_integer()) {
            profile.availability.planning_days =
                std::clamp(body["planning_days"].get<int>(), 1, 365);
          }
          if (body.contains("daily_hours") && body["daily_hours"].is_number()) {
            profile.availability.default_daily_hours =
                std::clamp(body["daily_hours"].get<double>(), 0.5, 16.0);
          }
          if (body.contains("off_days_per_week") && body["off_days_per_week"].is_number_integer()) {
            profile.availability.off_days_per_week =
                std::clamp(body["off_days_per_week"].get<int>(), 0, 6);
          }
        }

        std::unordered_map<std::string, ConceptKnowledgeState> states;
        if (body.contains("knowledge_states")) {
          states = parseKnowledgeStatesJson(body["knowledge_states"], student_id);
        } else if (persist_local) {
          states = store_->getAllStates(student_id);
        }

        std::optional<StudySchedule> prev_opt;
        if (persist_local) {
          profile.updated_at = nowIso();
          store_->upsertStudent(profile);
          prev_opt = store_->getLatestSchedule(student_id);
        }

        StudySchedule sched =
            engine_->generateSchedule(*active_reg, profile, states, "SCHEDULE_GENERATED", req_id);
        if (prev_opt.has_value()) {
          sched.version = prev_opt->version + 1;
          sched.previous_version = prev_opt->version;
          sched.schedule_id =
              "sched-" + student_id + "-v" + std::to_string(sched.version);
        } else if (body.contains("version") && body["version"].is_number_integer()) {
          sched.version = body["version"].get<int>();
          sched.schedule_id =
              "sched-" + student_id + "-v" + std::to_string(sched.version);
        }

        if (persist_local) {
          store_->saveSchedule(sched);
        }
        return jsonResponse(200, scheduleToJson(sched), req_id);
      });

  CROW_ROUTE(app, "/api/v1/schedules/recalculate")
      .methods(crow::HTTPMethod::POST)([this, resolveRequestRegistry](const crow::request &req) {
        const std::string req_id = nextReqId();
        nlohmann::json body;
        crow::response err_res;
        if (!parseJsonBody(req, body, err_res, req_id)) {
          return err_res;
        }

        const bool persist_local = body.value("persist_local", true);
        std::string student_id = body.value("student_id", "student-default");
        StudentProfile profile = persist_local
                                     ? getOrCreateStudent(student_id)
                                     : StudentProfile{student_id};

        if (body.contains("syllabus_id") && body["syllabus_id"].is_string()) {
          profile.target_syllabus_id = body["syllabus_id"].get<std::string>();
        }
        std::shared_ptr<SyllabusRegistry> active_reg;
        std::string syl_err;
        if (!resolveRequestRegistry(body, profile.target_syllabus_id, active_reg, syl_err)) {
          return errorResponse(400, "UNKNOWN_SYLLABUS", syl_err, req_id);
        }

        if (body.contains("availability") && body["availability"].is_object()) {
          applyAvailabilityJson(body["availability"], profile.availability);
        }
        if (body.contains("daily_hours") && body["daily_hours"].is_number()) {
          profile.availability.default_daily_hours =
              std::clamp(body["daily_hours"].get<double>(), 0.5, 16.0);
        }

        std::unordered_map<std::string, ConceptKnowledgeState> states;
        if (body.contains("knowledge_states")) {
          states = parseKnowledgeStatesJson(body["knowledge_states"], student_id);
        } else if (persist_local) {
          states = store_->getAllStates(student_id);
        }

        std::optional<StudySchedule> prev_opt;
        if (body.contains("previous_schedule")) {
          prev_opt = parseInlineScheduleJson(body["previous_schedule"]);
        } else if (persist_local) {
          prev_opt = store_->getLatestSchedule(student_id);
        }

        if (persist_local) {
          profile.updated_at = nowIso();
          store_->upsertStudent(profile);
        }

        int current_day_index = std::max(0, body.value("current_day_index", 0));
        std::string reason =
            body.value("triggering_event", "MANUAL_RECALIBRATION");

        StudySchedule next_sched =
            prev_opt.has_value()
                ? engine_->recalculateSchedule(*active_reg, profile, states, *prev_opt,
                                               current_day_index, reason, req_id)
                : engine_->generateSchedule(*active_reg, profile, states, reason, req_id);

        if (persist_local) {
          store_->saveSchedule(next_sched);
        }
        return jsonResponse(200, scheduleToJson(next_sched), req_id);
      });

  CROW_ROUTE(app, "/api/v1/knowledge-state/evaluate")
      .methods(crow::HTTPMethod::POST)([this, resolveRequestRegistry](const crow::request &req) {
        const std::string req_id = nextReqId();
        nlohmann::json body;
        crow::response err_res;
        if (!parseJsonBody(req, body, err_res, req_id)) {
          return err_res;
        }

        std::string student_id = body.value("student_id", "student-default");
        StudentProfile profile{student_id};
        if (body.contains("syllabus_id") && body["syllabus_id"].is_string()) {
          profile.target_syllabus_id = body["syllabus_id"].get<std::string>();
        }
        if (body.contains("availability") && body["availability"].is_object()) {
          applyAvailabilityJson(body["availability"], profile.availability);
        }

        std::shared_ptr<SyllabusRegistry> active_reg;
        std::string syl_err;
        if (!resolveRequestRegistry(body, profile.target_syllabus_id, active_reg, syl_err)) {
          return errorResponse(400, "UNKNOWN_SYLLABUS", syl_err, req_id);
        }

        std::unordered_map<std::string, ConceptKnowledgeState> states;
        if (body.contains("knowledge_states")) {
          states = parseKnowledgeStatesJson(body["knowledge_states"], student_id);
        }

        if (body.contains("assessments") && body["assessments"].is_array()) {
          for (const auto &aj : body["assessments"]) {
            std::string cid = aj.value("concept_id", "");
            if (cid.empty()) continue;
            AssessmentRecord rec;
            rec.assessment_id = nextRecordId("eval");
            rec.student_id = student_id;
            rec.concept_id = cid;
            rec.marks_obtained = std::max(0.0, aj.value("marks_obtained", 0.0));
            rec.max_marks = std::max(1e-3, aj.value("max_marks", 1.0));
            rec.total_questions = std::max(1, aj.value("total_questions", 1));
            rec.independent_questions = std::max(
                1, std::min(rec.total_questions,
                            aj.value("independent_questions", rec.total_questions)));
            rec.concept_coverage = std::clamp(aj.value("concept_coverage", 1.0), 0.1, 1.0);
            rec.reliability = std::clamp(aj.value("reliability", 0.9), 0.1, 1.0);
            rec.assessment_type = aj.value("assessment_type", "ai_test");
            rec.timestamp = nowIso();

            ConceptKnowledgeState st;
            auto it = states.find(cid);
            if (it != states.end()) {
              st = it->second;
            } else {
              st.student_id = student_id;
              st.concept_id = cid;
            }
            SchedulingEngine::updateMasteryFromAssessment(st, rec);
            engine_->updateLearningRateFromObservations(st);
            states[cid] = std::move(st);
          }
        }

        auto analyses = engine_->analyzeSyllabusConcepts(
            *active_reg, profile.target_syllabus_id, profile, states);

        nlohmann::json states_arr = nlohmann::json::array();
        for (const auto &[cid, st] : states) {
          states_arr.push_back(knowledgeStateToJson(st));
        }
        nlohmann::json analyses_arr = nlohmann::json::array();
        for (const auto &ca : analyses) {
          analyses_arr.push_back({{"concept_id", ca.concept_id},
                                  {"concept_name", ca.concept_name},
                                  {"chapter_id", ca.chapter_id},
                                  {"chapter_name", ca.chapter_name},
                                  {"subject_id", ca.subject_id},
                                  {"subject_name", ca.subject_name},
                                  {"mastery", ca.mastery},
                                  {"uncertainty", ca.uncertainty},
                                  {"academic_importance", ca.academic_importance},
                                  {"learning_priority", ca.learning_priority},
                                  {"revision_priority", ca.revision_priority},
                                  {"normalized_priority_importance", ca.normalized_priority_importance},
                                  {"learning_rate_known", ca.learning_rate_known},
                                  {"learning_rate_k", ca.learning_rate_k},
                                  {"required_learning_hours", ca.required_learning_hours},
                                  {"required_revision_hours", ca.required_revision_hours},
                                  {"retention", ca.retention},
                                  {"retention_stability_days", ca.retention_stability_days},
                                  {"revision_due_in_days", ca.revision_due_in_days},
                                  {"prerequisites_satisfied", ca.prerequisites_satisfied}});
        }
        return jsonResponse(200,
                            {{"syllabus_id", profile.target_syllabus_id},
                             {"knowledge_states", states_arr},
                             {"concept_analyses", analyses_arr}},
                            req_id);
      });

  CROW_ROUTE(app, "/api/v1/schedules/current")
      .methods(crow::HTTPMethod::GET)([this](const crow::request &req) {
        const std::string req_id = nextReqId();
        const char *sid_q = req.url_params.get("student_id");
        std::string student_id = sid_q ? std::string(sid_q) : "student-default";
        auto sched = store_->getLatestSchedule(student_id);
        if (!sched.has_value()) {
          return errorResponse(
              404, "NO_SCHEDULE",
              "No generated schedule found for student: " + student_id, req_id);
        }
        return jsonResponse(200, scheduleToJson(*sched), req_id);
      });

  CROW_ROUTE(app, "/api/v1/schedules/history")
      .methods(crow::HTTPMethod::GET)([this](const crow::request &req) {
        const std::string req_id = nextReqId();
        const char *sid_q = req.url_params.get("student_id");
        std::string student_id = sid_q ? std::string(sid_q) : "student-default";
        auto hist = store_->listScheduleHistory(student_id, 25);
        nlohmann::json arr = nlohmann::json::array();
        for (const auto &s : hist) {
          arr.push_back({{"schedule_id", s.schedule_id},
                         {"syllabus_id", s.syllabus_id},
                         {"version", s.version},
                         {"previous_version", s.previous_version.has_value()
                                                  ? nlohmann::json(*s.previous_version)
                                                  : nlohmann::json(nullptr)},
                         {"created_at", s.created_at},
                         {"triggering_event", s.triggering_event},
                         {"feasibility_ratio", s.feasibility.feasibility_ratio},
                         {"shortfall_hours", s.feasibility.shortfall_hours},
                         {"allocated_hours", s.feasibility.allocated_hours},
                         {"objective_score", s.objective.total_score},
                         {"diff",
                          {{"new_sessions", s.diff.new_sessions},
                           {"preserved_completed_sessions",
                            s.diff.preserved_completed_sessions},
                           {"removed_future_sessions",
                            s.diff.removed_future_sessions},
                           {"explanation", s.diff.explanation}}}});
        }
        return jsonResponse(200, {{"student_id", student_id}, {"versions", arr}},
                            req_id);
      });

  CROW_ROUTE(app, "/api/v1/schedules/validate")
      .methods(crow::HTTPMethod::POST)([this](const crow::request &req) {
        const std::string req_id = nextReqId();
        nlohmann::json body;
        crow::response err_res;
        if (!parseJsonBody(req, body, err_res, req_id)) {
          return err_res;
        }
        std::string student_id = body.value("student_id", "student-default");
        StudentProfile profile = getOrCreateStudent(student_id);
        auto sched = store_->getLatestSchedule(student_id);
        if (!sched.has_value()) {
          return errorResponse(404, "NO_SCHEDULE",
                               "No schedule to validate for student: " + student_id,
                               req_id);
        }
        auto chk = engine_->validateSchedule(*sched, profile.availability);
        return jsonResponse(200,
                            {{"schedule_id", sched->schedule_id},
                             {"version", sched->version},
                             {"valid", chk.valid},
                             {"violations", chk.violations},
                             {"feasibility",
                              {{"is_feasible", sched->feasibility.is_feasible},
                               {"shortfall_hours", sched->feasibility.shortfall_hours},
                               {"feasibility_ratio", sched->feasibility.feasibility_ratio}}}},
                            req_id);
      });

  CROW_ROUTE(app, "/api/v1/schedules/sessions/toggle")
      .methods(crow::HTTPMethod::POST)([this](const crow::request &req) {
        const std::string req_id = nextReqId();
        nlohmann::json body;
        crow::response err_res;
        if (!parseJsonBody(req, body, err_res, req_id)) {
          return err_res;
        }
        std::string student_id = body.value("student_id", "student-default");
        std::string session_id = body.value("session_id", "");
        if (session_id.empty()) {
          return errorResponse(400, "MISSING_FIELD", "session_id is required.",
                               req_id);
        }
        auto sched_opt = store_->getLatestSchedule(student_id);
        if (!sched_opt.has_value()) {
          return errorResponse(404, "NO_SCHEDULE", "No active schedule found.",
                               req_id);
        }

        bool target_completed = body.value("completed", true);
        if (!body.contains("completed")) {
          for (const auto &d : sched_opt->days) {
            for (const auto &s : d.sessions) {
              if (s.session_id == session_id) {
                target_completed = !s.completed;
              }
            }
          }
        }

        if (!store_->updateSessionCompletion(student_id, sched_opt->version,
                                             session_id, target_completed)) {
          return errorResponse(404, "SESSION_NOT_FOUND",
                               "Session not found in latest schedule: " + session_id,
                               req_id);
        }

        auto updated = store_->getLatestSchedule(student_id);
        return jsonResponse(200, scheduleToJson(*updated), req_id);
      });

  // --------------------------------------------------------------------------
  // Student, Availability, Assessment & Progress Endpoints
  // --------------------------------------------------------------------------
  CROW_ROUTE(app, "/api/v1/students")
      .methods(crow::HTTPMethod::GET)([this](const crow::request &) {
        const std::string req_id = nextReqId();
        nlohmann::json arr = nlohmann::json::array();
        for (const auto &s : store_->listStudents()) {
          arr.push_back(studentToJson(s));
        }
        return jsonResponse(200, {{"students", arr}}, req_id);
      });

  CROW_ROUTE(app, "/api/v1/students")
      .methods(crow::HTTPMethod::POST)([this](const crow::request &req) {
        const std::string req_id = nextReqId();
        nlohmann::json body;
        crow::response err_res;
        if (!parseJsonBody(req, body, err_res, req_id)) {
          return err_res;
        }
        std::string student_id = body.value("student_id", "student-default");
        StudentProfile p = getOrCreateStudent(student_id);
        if (body.contains("name") && body["name"].is_string()) {
          p.name = body["name"].get<std::string>();
        }
        if (body.contains("email") && body["email"].is_string()) {
          p.email = body["email"].get<std::string>();
        }
        if (body.contains("target_syllabus_id") &&
            body["target_syllabus_id"].is_string()) {
          std::string sid = body["target_syllabus_id"].get<std::string>();
          if (!syllabi_->hasSyllabus(sid)) {
            return errorResponse(400, "UNKNOWN_SYLLABUS",
                                 "Invalid target_syllabus_id: " + sid, req_id);
          }
          p.target_syllabus_id = sid;
        }
        if (body.contains("target_year") && body["target_year"].is_number_integer()) {
          p.target_year = body["target_year"].get<int>();
        }
        if (body.contains("availability") && body["availability"].is_object()) {
          applyAvailabilityJson(body["availability"], p.availability);
        }
        p.updated_at = nowIso();
        store_->upsertStudent(p);
        return jsonResponse(200, studentToJson(p), req_id);
      });

  CROW_ROUTE(app, "/api/v1/students/<string>")
      .methods(crow::HTTPMethod::GET)([this](const crow::request &,
                                             const std::string &student_id) {
        const std::string req_id = nextReqId();
        StudentProfile p = getOrCreateStudent(student_id);
        return jsonResponse(200, studentToJson(p), req_id);
      });

  CROW_ROUTE(app, "/api/v1/students/<string>/availability")
      .methods(crow::HTTPMethod::PUT)([this](const crow::request &req,
                                             const std::string &student_id) {
        const std::string req_id = nextReqId();
        nlohmann::json body;
        crow::response err_res;
        if (!parseJsonBody(req, body, err_res, req_id)) {
          return err_res;
        }
        StudentProfile p = getOrCreateStudent(student_id);
        applyAvailabilityJson(body, p.availability);
        p.updated_at = nowIso();
        store_->upsertStudent(p);

        auto prev = store_->getLatestSchedule(student_id);
        nlohmann::json res_json = {{"student", studentToJson(p)}};
        if (prev.has_value()) {
          auto states = store_->getAllStates(student_id);
          auto next_sched = engine_->recalculateSchedule(
              *syllabi_, p, states, *prev, 0, "AVAILABILITY_CHANGED", req_id);
          store_->saveSchedule(next_sched);
          res_json["schedule"] = scheduleToJson(next_sched);
        }
        return jsonResponse(200, res_json, req_id);
      });

  CROW_ROUTE(app, "/api/v1/students/<string>/assessments")
      .methods(crow::HTTPMethod::POST)([this](const crow::request &req,
                                              const std::string &student_id) {
        const std::string req_id = nextReqId();
        nlohmann::json body;
        crow::response err_res;
        if (!parseJsonBody(req, body, err_res, req_id)) {
          return err_res;
        }

        std::string concept_id = body.value("concept_id", "");
        if (concept_id.empty() || !body.contains("marks_obtained") ||
            !body.contains("max_marks")) {
          return errorResponse(
              400, "MISSING_FIELD",
              "concept_id, marks_obtained, and max_marks are required.", req_id);
        }
        double marks = body["marks_obtained"].get<double>();
        double max_marks = body["max_marks"].get<double>();
        if (max_marks <= 0.0 || marks < 0.0 || marks > max_marks) {
          return errorResponse(
              400, "INVALID_SCORE",
              "marks_obtained must be in [0, max_marks] with max_marks > 0.",
              req_id);
        }

        StudentProfile profile = getOrCreateStudent(student_id);
        AssessmentRecord rec;
        rec.assessment_id = nextRecordId("assess");
        rec.student_id = student_id;
        rec.concept_id = concept_id;
        rec.marks_obtained = marks;
        rec.max_marks = max_marks;
        rec.total_questions = std::max(1, body.value("total_questions", 1));
        rec.independent_questions =
            std::max(1, std::min(rec.total_questions,
                                 body.value("independent_questions", rec.total_questions)));
        rec.concept_coverage =
            std::clamp(body.value("concept_coverage", 1.0), 0.1, 1.0);
        rec.reliability =
            std::clamp(body.value("reliability", 1.0), 0.1, 1.0);
        rec.assessment_type = body.value("assessment_type", "practice");
        rec.timestamp = nowIso();

        store_->addAssessment(rec);

        ConceptKnowledgeState default_st;
        default_st.student_id = student_id;
        default_st.concept_id = concept_id;
        ConceptKnowledgeState st =
            store_->getState(student_id, concept_id).value_or(default_st);
        SchedulingEngine::updateMasteryFromAssessment(st, rec);
        engine_->updateLearningRateFromObservations(st);
        store_->upsertState(st);

        nlohmann::json out = {
            {"assessment_id", rec.assessment_id},
            {"knowledge_state", knowledgeStateToJson(st)},
        };

        auto prev = store_->getLatestSchedule(student_id);
        if (prev.has_value()) {
          auto all_states = store_->getAllStates(student_id);
          auto next_sched = engine_->recalculateSchedule(
              *syllabi_, profile, all_states, *prev,
              body.value("current_day_index", 0), "TEST_SUBMITTED",
              rec.assessment_id);
          store_->saveSchedule(next_sched);
          out["schedule_recalibrated"] = true;
          out["schedule_version"] = next_sched.version;
          out["schedule"] = scheduleToJson(next_sched);
        } else {
          out["schedule_recalibrated"] = false;
        }
        return jsonResponse(200, out, req_id);
      });

  CROW_ROUTE(app, "/api/v1/students/<string>/sessions")
      .methods(crow::HTTPMethod::POST)([this](const crow::request &req,
                                              const std::string &student_id) {
        const std::string req_id = nextReqId();
        nlohmann::json body;
        crow::response err_res;
        if (!parseJsonBody(req, body, err_res, req_id)) {
          return err_res;
        }
        std::string concept_id = body.value("concept_id", "");
        double dur = body.value("duration_hours", 0.0);
        if (concept_id.empty() || dur <= 0.0 || dur > 16.0) {
          return errorResponse(
              400, "INVALID_SESSION",
              "concept_id and duration_hours in (0, 16] are required.", req_id);
        }

        StudentProfile profile = getOrCreateStudent(student_id);
        ConceptKnowledgeState default_st;
        default_st.student_id = student_id;
        default_st.concept_id = concept_id;
        ConceptKnowledgeState st =
            store_->getState(student_id, concept_id).value_or(default_st);

        StudySessionRecord sess;
        sess.session_id = body.value("session_id", nextRecordId("studysess"));
        sess.student_id = student_id;
        sess.task_id = body.value("task_id", "");
        sess.concept_id = concept_id;
        sess.duration_hours = dur;
        sess.completed = body.value("completed", true);
        sess.self_reported_progress =
            std::clamp(body.value("self_reported_progress", 1.0), 0.0, 1.0);
        sess.pre_mastery = st.mastery;
        sess.post_mastery = body.value("post_mastery", 0.0);
        sess.session_type = body.value("session_type", "learning");
        sess.timestamp = nowIso();

        engine_->recordStudySession(st, sess);
        store_->addStudySession(sess);
        store_->upsertState(st);

        if (!sess.task_id.empty()) {
          auto latest = store_->getLatestSchedule(student_id);
          if (latest.has_value()) {
            store_->updateSessionCompletion(student_id, latest->version,
                                            sess.session_id, sess.completed);
          }
        }

        return jsonResponse(200,
                            {{"session_id", sess.session_id},
                             {"knowledge_state", knowledgeStateToJson(st)}},
                            req_id);
      });

  CROW_ROUTE(app, "/api/v1/students/<string>/revisions")
      .methods(crow::HTTPMethod::POST)([this](const crow::request &req,
                                              const std::string &student_id) {
        const std::string req_id = nextReqId();
        nlohmann::json body;
        crow::response err_res;
        if (!parseJsonBody(req, body, err_res, req_id)) {
          return err_res;
        }
        std::string concept_id = body.value("concept_id", "");
        if (concept_id.empty() || !body.contains("retrieval_score")) {
          return errorResponse(400, "MISSING_FIELD",
                               "concept_id and retrieval_score are required.",
                               req_id);
        }

        StudentProfile profile = getOrCreateStudent(student_id);
        ConceptKnowledgeState default_st;
        default_st.student_id = student_id;
        default_st.concept_id = concept_id;
        ConceptKnowledgeState st =
            store_->getState(student_id, concept_id).value_or(default_st);

        RevisionRecord rev;
        rev.revision_id = nextRecordId("rev");
        rev.student_id = student_id;
        rev.concept_id = concept_id;
        rev.duration_hours = std::clamp(body.value("duration_hours", 0.5), 0.1, 8.0);
        rev.retrieval_score =
            std::clamp(body["retrieval_score"].get<double>(), 0.0, 1.0);
        rev.stability_before = st.retention_stability_days;
        rev.timestamp = nowIso();

        engine_->updateRetentionFromRevision(st, rev);
        rev.stability_after = st.retention_stability_days;
        store_->addRevision(rev);
        store_->upsertState(st);

        return jsonResponse(200,
                            {{"revision_id", rev.revision_id},
                             {"stability_before", rev.stability_before},
                             {"stability_after", rev.stability_after},
                             {"knowledge_state", knowledgeStateToJson(st)}},
                            req_id);
      });

  CROW_ROUTE(app, "/api/v1/students/<string>/knowledge-state")
      .methods(crow::HTTPMethod::GET)([this](const crow::request &req,
                                             const std::string &student_id) {
        const std::string req_id = nextReqId();
        StudentProfile profile = getOrCreateStudent(student_id);
        const char *syl_q = req.url_params.get("syllabus_id");
        std::string syllabus_id =
            syl_q ? std::string(syl_q) : profile.target_syllabus_id;

        auto states = store_->getAllStates(student_id);
        auto analyses = engine_->analyzeSyllabusConcepts(*syllabi_, syllabus_id,
                                                         profile, states);

        nlohmann::json concepts_j = nlohmann::json::array();
        for (const auto &ca : analyses) {
          concepts_j.push_back({{"concept_id", ca.concept_id},
                                {"concept_name", ca.concept_name},
                                {"chapter_id", ca.chapter_id},
                                {"chapter_name", ca.chapter_name},
                                {"subject_id", ca.subject_id},
                                {"subject_name", ca.subject_name},
                                {"mastery", ca.mastery},
                                {"uncertainty", ca.uncertainty},
                                {"academic_importance", ca.academic_importance},
                                {"learning_priority", ca.learning_priority},
                                {"revision_priority", ca.revision_priority},
                                {"learning_rate_known", ca.learning_rate_known},
                                {"learning_rate_k", ca.learning_rate_k},
                                {"required_learning_hours", ca.required_learning_hours},
                                {"required_revision_hours", ca.required_revision_hours},
                                {"retention", ca.retention},
                                {"retention_stability_days", ca.retention_stability_days},
                                {"revision_due_in_days", ca.revision_due_in_days},
                                {"prerequisites_satisfied", ca.prerequisites_satisfied}});
        }
        return jsonResponse(200,
                            {{"student_id", student_id},
                             {"syllabus_id", syllabus_id},
                             {"concepts", concepts_j}},
                            req_id);
      });

  CROW_ROUTE(app, "/api/v1/students/<string>/progress")
      .methods(crow::HTTPMethod::GET)([this](const crow::request &,
                                             const std::string &student_id) {
        const std::string req_id = nextReqId();
        StudentProfile profile = getOrCreateStudent(student_id);
        auto states = store_->getAllStates(student_id);
        auto analyses = engine_->analyzeSyllabusConcepts(
            *syllabi_, profile.target_syllabus_id, profile, states);

        struct SubAgg {
          std::string subject_name;
          double mastery_sum = 0.0;
          double uncertainty_sum = 0.0;
          double req_hours = 0.0;
          int count = 0;
          int mastered_count = 0;
        };
        std::map<std::string, SubAgg> by_sub;
        double total_mastery = 0.0, total_uncertainty = 0.0, total_req_h = 0.0;

        for (const auto &ca : analyses) {
          auto &sa = by_sub[ca.subject_id];
          sa.subject_name = ca.subject_name;
          sa.mastery_sum += ca.mastery;
          sa.uncertainty_sum += ca.uncertainty;
          sa.req_hours += ca.total_required_hours;
          sa.count += 1;
          if (ca.mastery >= 0.80)
            sa.mastered_count += 1;

          total_mastery += ca.mastery;
          total_uncertainty += ca.uncertainty;
          total_req_h += ca.total_required_hours;
        }

        nlohmann::json subjects_j = nlohmann::json::array();
        for (const auto &[sid, sa] : by_sub) {
          subjects_j.push_back(
              {{"subject_id", sid},
               {"subject_name", sa.subject_name},
               {"concept_count", sa.count},
               {"mastered_count", sa.mastered_count},
               {"average_mastery", sa.count > 0 ? sa.mastery_sum / sa.count : 0.0},
               {"average_uncertainty",
                sa.count > 0 ? sa.uncertainty_sum / sa.count : 0.0},
               {"remaining_required_hours", sa.req_hours}});
        }

        auto assessments = store_->listAssessments(student_id, 20);
        nlohmann::json assess_j = nlohmann::json::array();
        for (const auto &a : assessments) {
          assess_j.push_back({{"assessment_id", a.assessment_id},
                              {"concept_id", a.concept_id},
                              {"marks_obtained", a.marks_obtained},
                              {"max_marks", a.max_marks},
                              {"assessment_type", a.assessment_type},
                              {"timestamp", a.timestamp}});
        }

        auto revisions = store_->listRevisions(student_id, 20);
        nlohmann::json rev_j = nlohmann::json::array();
        for (const auto &r : revisions) {
          rev_j.push_back({{"revision_id", r.revision_id},
                           {"concept_id", r.concept_id},
                           {"retrieval_score", r.retrieval_score},
                           {"stability_after", r.stability_after},
                           {"timestamp", r.timestamp}});
        }

        const int n = static_cast<int>(analyses.size());
        return jsonResponse(
            200,
            {{"student_id", student_id},
             {"syllabus_id", profile.target_syllabus_id},
             {"total_concepts", n},
             {"overall_mastery", n > 0 ? total_mastery / n : 0.0},
             {"overall_uncertainty", n > 0 ? total_uncertainty / n : 0.0},
             {"total_remaining_required_hours", total_req_h},
             {"subjects", subjects_j},
             {"recent_assessments", assess_j},
             {"recent_revisions", rev_j}},
            req_id);
      });
}

} // namespace studify::api
