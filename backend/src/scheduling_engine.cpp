#include "scheduling_engine.hpp"
#include <algorithm>
#include <cctype>
#include <chrono>
#include <cmath>
#include <ctime>
#include <iomanip>
#include <numeric>
#include <sstream>
#include <unordered_set>

namespace studify {

namespace {

std::string addDaysToIsoDate(const std::string &start_date, int offset_days) {
  std::tm tm{};
  std::istringstream iss(start_date);
  iss >> std::get_time(&tm, "%Y-%m-%d");
  if (iss.fail()) {
    tm.tm_year = 2026 - 1900;
    tm.tm_mon = 11;
    tm.tm_mday = 8;
  }
  tm.tm_hour = 12;
  std::time_t t = std::mktime(&tm);
  t += static_cast<std::time_t>(offset_days) * 86400;
  std::tm out_tm{};
  localtime_r(&t, &out_tm);
  std::ostringstream oss;
  oss << std::put_time(&out_tm, "%Y-%m-%d");
  return oss.str();
}

bool isActivityOrPractical(const ConceptRef &cref) {
  auto toLow = [](std::string s) {
    for (char &ch : s) {
      ch = static_cast<char>(std::tolower(static_cast<unsigned char>(ch)));
    }
    return s;
  };
  const auto &co = *cref.concept_def;
  const std::string comp = toLow(co.component_type);
  if (comp == "practical" || comp == "activity" || comp == "lab" ||
      comp == "project") {
    return true;
  }
  const std::string hay =
      toLow(cref.chapter_name + " " + co.name + " " + cref.chapter_id + " " +
            co.id);
  for (const char *kw :
       {"practical", "lab activit", "non-summative", "formative-only",
        "formative only", "internal assessment", "investigatory project",
        "activity test", "viva"}) {
    if (hay.find(kw) != std::string::npos) {
      return true;
    }
  }
  return false;
}

std::vector<ConceptAnalysis> selectCoverableAnalyses(
    const SyllabusRegistry &registry,
    const std::string &syllabus_id,
    const std::vector<ConceptAnalysis> &analyses,
    double available_hours) {
  double total_req = 0.0;
  for (const auto &ca : analyses) {
    total_req += ca.total_required_hours;
  }
  if (total_req <= available_hours + 1e-6 || analyses.empty() ||
      available_hours <= 0.0) {
    return analyses;
  }

  std::unordered_map<std::string, size_t> idx_by_id;
  idx_by_id.reserve(analyses.size());
  for (size_t i = 0; i < analyses.size(); ++i) {
    idx_by_id[analyses[i].concept_id] = i;
  }

  std::vector<size_t> order(analyses.size());
  std::iota(order.begin(), order.end(), 0);
  std::sort(order.begin(), order.end(), [&](size_t a, size_t b) {
    const double sa = 0.55 * analyses[a].normalized_priority_importance +
                      0.45 * analyses[a].academic_importance;
    const double sb = 0.55 * analyses[b].normalized_priority_importance +
                      0.45 * analyses[b].academic_importance;
    if (std::abs(sa - sb) > 1e-9) {
      return sa > sb;
    }
    return analyses[a].academic_importance > analyses[b].academic_importance;
  });

  std::vector<bool> kept(analyses.size(), false);
  double used_hours = 0.0;

  auto addWithPrereqs = [&](auto &self, size_t idx) -> void {
    if (kept[idx]) {
      return;
    }
    auto cref_opt =
        registry.findConcept(syllabus_id, analyses[idx].concept_id);
    if (cref_opt.has_value() && cref_opt->concept_def) {
      for (const auto &pid : cref_opt->concept_def->prerequisites) {
        auto it = idx_by_id.find(pid);
        if (it != idx_by_id.end() && !kept[it->second]) {
          self(self, it->second);
        }
      }
    }
    if (used_hours <= available_hours + 0.25 || used_hours == 0.0) {
      kept[idx] = true;
      used_hours += analyses[idx].total_required_hours;
    }
  };

  for (size_t idx : order) {
    if (used_hours >= available_hours) {
      break;
    }
    if (!kept[idx]) {
      addWithPrereqs(addWithPrereqs, idx);
    }
  }

  std::vector<ConceptAnalysis> filtered;
  filtered.reserve(analyses.size());
  for (size_t idx : order) {
    if (kept[idx]) {
      filtered.push_back(analyses[idx]);
    }
  }
  return filtered;
}

std::string nowIsoTimestamp() {
  auto now = std::chrono::system_clock::now();
  std::time_t t = std::chrono::system_clock::to_time_t(now);
  std::tm tm{};
  gmtime_r(&t, &tm);
  std::ostringstream oss;
  oss << std::put_time(&tm, "%Y-%m-%dT%H:%M:%SZ");
  return oss.str();
}

double roundQuarterHour(double h) {
  return std::round(h * 4.0) / 4.0;
}

} // namespace

SchedulingEngine::SchedulingEngine(EngineConfig cfg) : cfg_(cfg) {}

double SchedulingEngine::computeEvidenceWeight(const AssessmentRecord &rec) {
  int eff_indep = std::max(1, std::min(rec.total_questions, rec.independent_questions));
  double cov = std::clamp(rec.concept_coverage, 0.1, 1.0);
  double rel = std::clamp(rec.reliability, 0.1, 1.0);
  // Diminishing returns for multiple independent questions; correlated repeats don't inflate weight
  double w = rel * cov * std::sqrt(static_cast<double>(eff_indep)) * 2.0;
  return std::clamp(w, 0.25, 8.0);
}

double SchedulingEngine::computeMasteryVariance(double alpha, double beta) {
  double a = std::max(1e-6, alpha);
  double b = std::max(1e-6, beta);
  double s = a + b;
  return (a * b) / (s * s * (s + 1.0));
}

double SchedulingEngine::computeUncertainty(double alpha, double beta) {
  return std::sqrt(std::max(0.0, computeMasteryVariance(alpha, beta)));
}

void SchedulingEngine::updateMasteryFromAssessment(ConceptKnowledgeState &state,
                                                   const AssessmentRecord &rec) {
  double max_m = std::max(1e-6, rec.max_marks);
  double q = std::clamp(rec.marks_obtained / max_m, 0.0, 1.0);
  double w = computeEvidenceWeight(rec);

  state.alpha = std::max(0.1, state.alpha) + w * q;
  state.beta = std::max(0.1, state.beta) + w * (1.0 - q);
  state.mastery = state.alpha / (state.alpha + state.beta);
  state.uncertainty = computeUncertainty(state.alpha, state.beta);
  state.assessment_count += 1;
  if (state.mastery >= 0.50) {
    state.first_pass_completed = true;
  }
  state.last_updated_at = rec.timestamp.empty() ? nowIsoTimestamp() : rec.timestamp;

  // Record longitudinal observation if hours > 0 or initial baseline
  state.observations.push_back({state.learning_hours_spent, state.mastery, w, state.last_updated_at});
}

void SchedulingEngine::updateLearningRateFromObservations(
    ConceptKnowledgeState &state) const {
  // Fit ln(1 - M_j) = a - k_i * h_j via weighted linear regression
  std::vector<const LearningObservation *> valid;
  for (const auto &obs : state.observations) {
    if (std::isfinite(obs.cumulative_hours) && obs.cumulative_hours >= 0.0 &&
        std::isfinite(obs.observed_mastery) && obs.weight > 0.0) {
      valid.push_back(&obs);
    }
  }

  if (valid.size() < 2) {
    state.learning_rate_known = false;
    state.learning_rate_k = cfg_.provisional_k;
    return;
  }

  double min_h = 1e9, max_h = -1e9;
  for (const auto *o : valid) {
    min_h = std::min(min_h, o->cumulative_hours);
    max_h = std::max(max_h, o->cumulative_hours);
  }
  if (max_h - min_h < 0.25) {
    state.learning_rate_known = false;
    state.learning_rate_k = cfg_.provisional_k;
    return;
  }

  double w_sum = 0.0, wh_sum = 0.0, wy_sum = 0.0;
  for (const auto *o : valid) {
    double m = std::clamp(o->observed_mastery, 0.01, 0.99);
    double y = std::log(1.0 - m);
    w_sum += o->weight;
    wh_sum += o->weight * o->cumulative_hours;
    wy_sum += o->weight * y;
  }

  if (w_sum <= 1e-9) {
    state.learning_rate_known = false;
    state.learning_rate_k = cfg_.provisional_k;
    return;
  }

  double h_bar = wh_sum / w_sum;
  double y_bar = wy_sum / w_sum;
  double num = 0.0, den = 0.0;
  for (const auto *o : valid) {
    double m = std::clamp(o->observed_mastery, 0.01, 0.99);
    double y = std::log(1.0 - m);
    double dh = o->cumulative_hours - h_bar;
    double dy = y - y_bar;
    num += o->weight * dh * dy;
    den += o->weight * dh * dh;
  }

  if (den <= 1e-9) {
    state.learning_rate_known = false;
    state.learning_rate_k = cfg_.provisional_k;
    return;
  }

  double k = -(num / den);
  if (!std::isfinite(k) || k <= 0.0) {
    // Non-positive slope: student didn't progress with hours; keep provisional and signal remediation
    state.learning_rate_known = false;
    state.learning_rate_k = cfg_.provisional_k * 0.75;
    return;
  }

  state.learning_rate_known = true;
  state.learning_rate_k = std::clamp(k, 0.03, 1.50);
}

double SchedulingEngine::computeRequiredLearningHours(double current_mastery,
                                                      double target_mastery,
                                                      double learning_rate_k) {
  double m0 = std::clamp(current_mastery, 0.0, 0.98);
  double m_star = std::clamp(target_mastery, 0.1, 0.98);
  if (m0 >= m_star) {
    return 0.0;
  }
  double k = std::max(0.03, learning_rate_k);
  double h = (1.0 / k) * std::log((1.0 - m0) / (1.0 - m_star));
  return std::clamp(h, 0.0, 40.0);
}

double SchedulingEngine::computeRetention(double days_elapsed,
                                          double stability_days) {
  double t = std::max(0.0, days_elapsed);
  double s = std::max(0.5, stability_days);
  return std::exp(-t / s);
}

double SchedulingEngine::computeRevisionDueDays(double stability_days) const {
  double s = std::max(0.5, stability_days);
  double r_min = std::clamp(cfg_.min_retention_threshold, 0.1, 0.99);
  return -s * std::log(r_min);
}

void SchedulingEngine::updateRetentionFromRevision(ConceptKnowledgeState &state,
                                                   const RevisionRecord &rev) const {
  double q = std::clamp(rev.retrieval_score, 0.0, 1.0);
  double factor = 1.0 + cfg_.retention_gain_a * q - cfg_.retention_loss_b * (1.0 - q);
  state.retention_stability_days =
      std::clamp(state.retention_stability_days * factor, 1.0, 120.0);
  state.days_since_last_retrieval = 0.0;
  state.current_retention = 1.0;
  state.revision_hours_spent += std::max(0.0, rev.duration_hours);
  state.revision_count += 1;
  state.last_retrieval_at = rev.timestamp.empty() ? nowIsoTimestamp() : rev.timestamp;
  state.last_updated_at = state.last_retrieval_at;
}

void SchedulingEngine::recordStudySession(ConceptKnowledgeState &state,
                                          const StudySessionRecord &session) const {
  double dur = std::max(0.0, session.duration_hours);
  if (session.session_type == "revision" ||
      session.session_type == "retrieval_practice") {
    state.revision_hours_spent += dur;
    state.days_since_last_retrieval = 0.0;
    state.current_retention = 1.0;
    state.last_retrieval_at =
        session.timestamp.empty() ? nowIsoTimestamp() : session.timestamp;
  } else {
    state.learning_hours_spent += dur;
    if (session.completed && session.self_reported_progress >= 0.7) {
      state.first_pass_completed = true;
    }
    // Slight Bayesian-evidence-free conservative projection update only if session completed with progress
    // Actual mastery updates should primarily come from assessments; if post_mastery > 0 is explicitly observed, record it
    if (session.post_mastery > 0.0 && session.post_mastery <= 1.0) {
      state.observations.push_back(
          {state.learning_hours_spent, session.post_mastery, 0.75,
           session.timestamp.empty() ? nowIsoTimestamp() : session.timestamp});
      updateLearningRateFromObservations(state);
    }
  }
  state.last_updated_at =
      session.timestamp.empty() ? nowIsoTimestamp() : session.timestamp;
}

std::vector<ConceptAnalysis> SchedulingEngine::analyzeSyllabusConcepts(
    const SyllabusRegistry &registry,
    const std::string &syllabus_id,
    const StudentProfile &profile,
    const std::unordered_map<std::string, ConceptKnowledgeState> &states) const {
  auto concepts = registry.getConceptsTopological(syllabus_id);
  std::vector<ConceptAnalysis> out;
  out.reserve(concepts.size());

  auto getState = [&](const std::string &cid) -> ConceptKnowledgeState {
    auto it = states.find(cid);
    if (it != states.end()) {
      return it->second;
    }
    ConceptKnowledgeState def;
    def.student_id = profile.student_id;
    def.concept_id = cid;
    def.target_mastery = cfg_.default_target_mastery;
    return def;
  };

  for (const auto &cref : concepts) {
    if (isActivityOrPractical(cref)) {
      continue;
    }
    const ConceptDef &co = *cref.concept_def;
    ConceptKnowledgeState st = getState(co.id);
    updateLearningRateFromObservations(st);

    ConceptAnalysis ca;
    ca.concept_id = co.id;
    ca.concept_name = co.name;
    ca.chapter_id = cref.chapter_id;
    ca.chapter_name = cref.chapter_name;
    ca.subject_id = cref.subject_id;
    ca.subject_name = cref.subject_name;

    ca.mastery = std::clamp(st.mastery, 0.0, 1.0);
    ca.uncertainty = computeUncertainty(st.alpha, st.beta);
    ca.academic_importance = std::clamp(co.effective_importance, 0.05, 1.0);
    ca.deficit = 1.0 - ca.mastery;
    ca.uncertainty_adjusted_deficit =
        std::min(1.0, ca.deficit + cfg_.uncertainty_gamma * ca.uncertainty);

    // Check prerequisite mastery
    bool prereq_ok = true;
    for (const auto &pid : co.prerequisites) {
      if (registry.findConcept(syllabus_id, pid).has_value()) {
        auto pst = getState(pid);
        if (pst.mastery < cfg_.prereq_mastery_threshold) {
          prereq_ok = false;
          break;
        }
      }
    }
    ca.prerequisites_satisfied = prereq_ok;

    // Deadline lookup (concept -> chapter -> subject -> planning horizon)
    double deadline_days = static_cast<double>(profile.availability.planning_days);
    auto checkDeadline = [&](const std::string &k) {
      auto dit = profile.availability.subject_deadlines_days.find(k);
      if (dit != profile.availability.subject_deadlines_days.end()) {
        deadline_days = std::min(deadline_days, std::max(1.0, dit->second));
      }
    };
    checkDeadline(co.id);
    checkDeadline(cref.chapter_id);
    checkDeadline(cref.subject_id);

    double u_deadline =
        1.0 + cfg_.deadline_eta *
                  std::max(0.0, (cfg_.deadline_ref_days - deadline_days) /
                                    cfg_.deadline_ref_days);
    u_deadline = std::min(1.0 + cfg_.deadline_eta, u_deadline);

    double c_factor = prereq_ok ? 1.0 : 0.35;
    ca.learning_priority =
        ca.academic_importance * ca.uncertainty_adjusted_deficit * c_factor * u_deadline;

    ca.learning_rate_known = st.learning_rate_known;
    ca.learning_rate_k = st.learning_rate_k;
    ca.required_learning_hours = roundQuarterHour(computeRequiredLearningHours(
        ca.mastery, st.target_mastery, ca.learning_rate_k));

    ca.retention_stability_days = st.retention_stability_days;
    ca.retention =
        st.first_pass_completed
            ? computeRetention(st.days_since_last_retrieval, st.retention_stability_days)
            : 1.0;
    double due_interval = computeRevisionDueDays(st.retention_stability_days);
    ca.revision_due_in_days = due_interval - st.days_since_last_retrieval;

    if (st.first_pass_completed &&
        (ca.retention < cfg_.min_retention_threshold ||
         ca.revision_due_in_days <= static_cast<double>(profile.availability.planning_days))) {
      double rev_urgency = (ca.revision_due_in_days <= 0.0) ? 1.5 : 1.0;
      ca.revision_priority =
          ca.academic_importance * (1.0 - ca.retention + 0.15) * rev_urgency;
      ca.required_revision_hours =
          (ca.revision_due_in_days <= 0.0) ? 0.75 : 0.5;
    } else {
      ca.revision_priority = 0.0;
      ca.required_revision_hours = 0.0;
    }

    ca.total_required_hours =
        ca.required_learning_hours + ca.required_revision_hours;
    out.push_back(std::move(ca));
  }

  // Normalize combined (importance, priority) across all concepts into [0, 1]
  double max_raw = 1e-9;
  for (const auto &ca : out) {
    double raw = 0.45 * ca.academic_importance +
                 0.55 * std::max(ca.learning_priority, ca.revision_priority);
    max_raw = std::max(max_raw, raw);
  }
  for (auto &ca : out) {
    double raw = 0.45 * ca.academic_importance +
                 0.55 * std::max(ca.learning_priority, ca.revision_priority);
    ca.normalized_priority_importance = std::clamp(raw / max_raw, 0.0, 1.0);
  }

  return out;
}

std::vector<StudyTask> SchedulingEngine::generateTasks(
    const SyllabusRegistry &registry,
    const std::string &syllabus_id,
    const StudentProfile &profile,
    const std::unordered_map<std::string, ConceptKnowledgeState> &states,
    const std::vector<ConceptAnalysis> &analyses) const {
  std::vector<StudyTask> tasks;
  const double min_sess = std::max(0.25, profile.availability.min_session_hours);
  const double max_sess = std::max(min_sess, profile.availability.max_session_hours);

  for (const auto &ca : analyses) {
    auto cref_opt = registry.findConcept(syllabus_id, ca.concept_id);
    if (!cref_opt.has_value() || !cref_opt->concept_def) {
      continue;
    }
    const ConceptDef &co = *cref_opt->concept_def;

    ConceptKnowledgeState st;
    auto st_it = states.find(co.id);
    if (st_it != states.end()) {
      st = st_it->second;
    } else {
      st.concept_id = co.id;
      st.target_mastery = cfg_.default_target_mastery;
    }

    double deadline_days = static_cast<double>(profile.availability.planning_days);
    for (const auto &k : {co.id, ca.chapter_id, ca.subject_id}) {
      auto dit = profile.availability.subject_deadlines_days.find(k);
      if (dit != profile.availability.subject_deadlines_days.end()) {
        deadline_days = std::min(deadline_days, std::max(1.0, dit->second));
      }
    }
    int latest_day = std::max(0, std::min(profile.availability.planning_days - 1,
                                          static_cast<int>(std::floor(deadline_days)) - 1));

    // Only add a standalone diagnostic assessment for top-priority unassessed concepts
    if (st.assessment_count == 0 && ca.normalized_priority_importance >= 0.75 &&
        ca.required_learning_hours >= 1.5) {
      StudyTask diag;
      diag.task_id = "task-" + co.id + "-assess-1";
      diag.concept_id = co.id;
      diag.concept_name = co.name;
      diag.chapter_id = ca.chapter_id;
      diag.chapter_name = ca.chapter_name;
      diag.subject_id = ca.subject_id;
      diag.subject_name = ca.subject_name;
      diag.type = TaskType::Assessment;
      diag.estimated_duration_hours = min_sess;
      diag.expected_benefit = ca.academic_importance * ca.uncertainty * 0.85;
      diag.marginal_utility_per_hour =
          (diag.expected_benefit / diag.estimated_duration_hours) *
          (0.40 + 1.25 * ca.normalized_priority_importance);
      diag.prerequisite_concept_ids = co.prerequisites;
      diag.deadline_days = deadline_days;
      diag.earliest_day = 0;
      diag.latest_day = latest_day;
      diag.eligible = true;
      diag.confidence = 0.4;
      diag.rationale = "Baseline diagnostic assessment (high mastery uncertainty U=" +
                       std::to_string(ca.uncertainty).substr(0, 4) + ")";
      tasks.push_back(std::move(diag));
    }

    // Learning / Remediation / Practice tasks when mastery < target
    double rem_h = ca.required_learning_hours;
    if (rem_h >= 0.25) {
      double simulated_m = ca.mastery;
      const double imp_chunk = roundQuarterHour(
          min_sess + ca.normalized_priority_importance * (max_sess - min_sess));
      int seq = 1;
      while (rem_h >= 0.25 && seq <= 6) {
        double chunk = std::min(max_sess, std::max(min_sess, imp_chunk));
        if (rem_h < chunk) {
          chunk = std::max(min_sess, roundQuarterHour(rem_h));
        }

        TaskType ttype = TaskType::InitialLearning;
        if (!ca.prerequisites_satisfied ||
            (st.learning_hours_spent > 1.5 && ca.mastery < 0.45)) {
          ttype = TaskType::Remediation;
        } else if (!st.first_pass_completed && seq == 1) {
          ttype = TaskType::InitialLearning;
        } else if (simulated_m < 0.65) {
          ttype = TaskType::GuidedPractice;
        } else if (simulated_m < 0.78) {
          ttype = TaskType::IndependentPractice;
        } else {
          ttype = TaskType::RetrievalPractice;
        }

        double dm = (1.0 - simulated_m) * (1.0 - std::exp(-ca.learning_rate_k * chunk));
        double dv = ca.academic_importance * dm;
        double u_dl = 1.0 + cfg_.deadline_eta *
                                std::max(0.0, (cfg_.deadline_ref_days - deadline_days) /
                                                  cfg_.deadline_ref_days);
        dv *= std::min(1.0 + cfg_.deadline_eta, u_dl);

        StudyTask tk;
        tk.task_id = "task-" + co.id + "-" + taskTypeToString(ttype) + "-" + std::to_string(seq);
        tk.concept_id = co.id;
        tk.concept_name = co.name;
        tk.chapter_id = ca.chapter_id;
        tk.chapter_name = ca.chapter_name;
        tk.subject_id = ca.subject_id;
        tk.subject_name = ca.subject_name;
        tk.type = ttype;
        tk.estimated_duration_hours = chunk;
        tk.expected_benefit = dv;
        tk.marginal_utility_per_hour =
            (dv / chunk) * (0.40 + 1.25 * ca.normalized_priority_importance);
        tk.prerequisite_concept_ids = co.prerequisites;
        tk.deadline_days = deadline_days;
        tk.earliest_day = 0;
        tk.latest_day = latest_day;
        tk.eligible = true;
        tk.confidence = ca.learning_rate_known ? 0.85 : 0.50;
        tk.rationale =
            "Mastery=" + std::to_string(static_cast<int>(std::round(ca.mastery * 100))) +
            "%, I=" + std::to_string(ca.academic_importance).substr(0, 4) +
            (ca.learning_rate_known ? "" : " (provisional k)");
        tasks.push_back(std::move(tk));

        simulated_m = std::min(0.98, simulated_m + dm);
        rem_h -= chunk;
        ++seq;
      }
    }

    // Separate revision task if retention requires maintenance
    if (ca.required_revision_hours >= 0.25) {
      StudyTask rev;
      rev.task_id = "task-" + co.id + "-revision-1";
      rev.concept_id = co.id;
      rev.concept_name = co.name;
      rev.chapter_id = ca.chapter_id;
      rev.chapter_name = ca.chapter_name;
      rev.subject_id = ca.subject_id;
      rev.subject_name = ca.subject_name;
      rev.type = TaskType::Revision;
      rev.estimated_duration_hours =
          std::max(min_sess, std::min(max_sess, ca.required_revision_hours));
      double dr = std::max(0.05, 1.0 - ca.retention);
      rev.expected_benefit = ca.academic_importance * dr;
      rev.marginal_utility_per_hour =
          rev.expected_benefit / rev.estimated_duration_hours;
      rev.prerequisite_concept_ids = co.prerequisites;
      rev.deadline_days = deadline_days;
      int due_day = std::max(0, static_cast<int>(std::round(ca.revision_due_in_days)));
      rev.earliest_day = std::min(latest_day, std::max(0, due_day - 1));
      rev.latest_day = latest_day;
      rev.eligible = true;
      rev.confidence = 0.80;
      rev.rationale =
          "Retention R=" + std::to_string(static_cast<int>(std::round(ca.retention * 100))) +
          "% (due in " + std::to_string(static_cast<int>(std::round(ca.revision_due_in_days))) + "d)";
      tasks.push_back(std::move(rev));
    }
  }

  return tasks;
}

std::vector<ScheduleDay>
SchedulingEngine::buildEmptyDays(const AvailabilityConfig &avail) const {
  std::vector<ScheduleDay> days;
  const int n = std::max(1, avail.planning_days);
  days.reserve(static_cast<size_t>(n));

  std::unordered_map<int, DayAvailability> overrides;
  for (const auto &d : avail.custom_days) {
    overrides[d.day_offset] = d;
  }

  for (int i = 0; i < n; ++i) {
    ScheduleDay sd;
    sd.day_number = i + 1;
    sd.day_index = i;
    sd.date = addDaysToIsoDate(avail.start_date, i);

    auto ov = overrides.find(i);
    if (ov != overrides.end()) {
      sd.is_rest_day = ov->second.is_rest_day;
      sd.capacity_hours = ov->second.availableHours();
      if (!ov->second.date.empty()) {
        sd.date = ov->second.date;
      }
    } else {
      int off = std::clamp(avail.off_days_per_week, 0, 6);
      sd.is_rest_day = (off > 0) && ((i % 7) >= (7 - off));
      sd.capacity_hours = sd.is_rest_day ? 0.0 : std::max(0.0, avail.default_daily_hours);
    }
    days.push_back(std::move(sd));
  }
  return days;
}

void SchedulingEngine::runGreedyAllocation(
    std::vector<ScheduleDay> &days,
    std::vector<StudyTask> &tasks,
    std::vector<StudyTask> &unscheduled,
    const std::unordered_map<std::string, ConceptAnalysis> &analysis_map,
    const AvailabilityConfig &avail,
    int min_day_index) const {
  // Track prerequisite completion day/end_minute per concept across already scheduled sessions
  std::unordered_map<std::string, std::pair<int, int>> concept_last_end;
  for (const auto &d : days) {
    for (const auto &s : d.sessions) {
      auto it = concept_last_end.find(s.concept_id);
      if (it == concept_last_end.end() ||
          std::tie(d.day_index, s.end_minute) > std::tie(it->second.first, it->second.second)) {
        concept_last_end[s.concept_id] = {d.day_index, s.end_minute};
      }
    }
  }

  auto findFirstWindowStart = [&](const ScheduleDay &day) -> int {
    int base_start = 9 * 60; // 09:00 default
    if (!avail.custom_days.empty()) {
      for (const auto &cd : avail.custom_days) {
        if (cd.day_offset == day.day_index && !cd.windows.empty()) {
          base_start = cd.windows[0].start_minute;
          break;
        }
      }
    }
    if (day.sessions.empty()) {
      return base_start;
    }
    int max_end = base_start;
    for (const auto &s : day.sessions) {
      max_end = std::max(max_end, s.end_minute);
    }
    int break_min = static_cast<int>(std::round(avail.break_hours * 60.0));
    return max_end + break_min;
  };

  std::vector<bool> placed(tasks.size(), false);
  std::unordered_set<std::string> placed_task_ids;

  // Iterative greedy selection by highest marginal benefit per unit time G_j
  while (true) {
    int best_idx = -1;
    int best_day = -1;
    double best_score = -1.0;

    for (size_t ti = 0; ti < tasks.size(); ++ti) {
      if (placed[ti] || tasks[ti].completed || !tasks[ti].eligible) {
        continue;
      }
      const auto &tk = tasks[ti];

      // Determine earliest feasible day given prerequisites
      int min_d = std::max(min_day_index, tk.earliest_day);
      bool prereq_ready = true;
      for (const auto &pre_cid : tk.prerequisite_concept_ids) {
        // Check if there is an unplaced learning task for pre_cid
        bool pending_pre = false;
        for (size_t pj = 0; pj < tasks.size(); ++pj) {
          if (!placed[pj] && !tasks[pj].completed &&
              tasks[pj].concept_id == pre_cid &&
              tasks[pj].type != TaskType::Revision) {
            pending_pre = true;
            break;
          }
        }
        if (pending_pre) {
          prereq_ready = false;
          break;
        }
        auto pit = concept_last_end.find(pre_cid);
        if (pit != concept_last_end.end()) {
          min_d = std::max(min_d, pit->second.first);
        }
      }
      if (!prereq_ready) {
        continue;
      }

      // Do not schedule practice/revision before unplaced initial learning/remediation of same concept
      if (tk.type == TaskType::GuidedPractice ||
          tk.type == TaskType::IndependentPractice ||
          tk.type == TaskType::RetrievalPractice ||
          tk.type == TaskType::Revision) {
        bool pending_learn = false;
        for (size_t pj = 0; pj < tasks.size(); ++pj) {
          if (!placed[pj] && !tasks[pj].completed &&
              tasks[pj].concept_id == tk.concept_id &&
              (tasks[pj].type == TaskType::InitialLearning ||
               tasks[pj].type == TaskType::Remediation)) {
            pending_learn = true;
            break;
          }
        }
        if (pending_learn) {
          continue;
        }
        auto lit = concept_last_end.find(tk.concept_id);
        if (lit != concept_last_end.end()) {
          min_d = std::max(min_d, tk.type == TaskType::Revision ? lit->second.first + 1
                                                                : lit->second.first);
        }
      }

      // Prefer earliest day without an existing session of the same concept
      // so every day balances high-importance (longer) & lower-importance (shorter) work
      int chosen_day = -1;
      int fallback_day = -1;
      const int max_d = std::min<int>(tk.latest_day, static_cast<int>(days.size()) - 1);
      for (int d = min_d; d <= max_d; ++d) {
        const auto &day_ref = days[static_cast<size_t>(d)];
        if (day_ref.is_rest_day) {
          continue;
        }
        double rem_cap = day_ref.capacity_hours - day_ref.hours_allocated;
        if (rem_cap + 1e-6 >= tk.estimated_duration_hours) {
          if (fallback_day < 0) {
            fallback_day = d;
          }
          bool same_concept_on_day = false;
          for (const auto &s : day_ref.sessions) {
            if (s.concept_id == tk.concept_id) {
              same_concept_on_day = true;
              break;
            }
          }
          if (!same_concept_on_day) {
            chosen_day = d;
            break;
          }
        }
      }
      if (chosen_day < 0) {
        chosen_day = fallback_day;
      }

      if (chosen_day < 0) {
        continue;
      }

      double g = tk.marginal_utility_per_hour;
      // Tie-break deterministically by importance & topological index
      if (g > best_score + 1e-12) {
        best_score = g;
        best_idx = static_cast<int>(ti);
        best_day = chosen_day;
      }
    }

    if (best_idx < 0) {
      break;
    }

    const auto &tk = tasks[static_cast<size_t>(best_idx)];
    auto &day = days[static_cast<size_t>(best_day)];
    int dur_min = std::max(15, static_cast<int>(std::round(tk.estimated_duration_hours * 60.0)));
    int start_min = findFirstWindowStart(day);

    // Ensure start(b) >= end(a) if prerequisite is on the same day
    for (const auto &pre_cid : tk.prerequisite_concept_ids) {
      auto pit = concept_last_end.find(pre_cid);
      if (pit != concept_last_end.end() && pit->second.first == best_day) {
        start_min = std::max(start_min, pit->second.second);
      }
    }

    ScheduledSession sess;
    sess.session_id = "sess-" + std::to_string(day.day_number) + "-" +
                      std::to_string(day.sessions.size() + 1) + "-" + tk.concept_id;
    sess.task_id = tk.task_id;
    sess.concept_id = tk.concept_id;
    sess.concept_name = tk.concept_name;
    sess.chapter_id = tk.chapter_id;
    sess.chapter_name = tk.chapter_name;
    sess.subject_id = tk.subject_id;
    sess.subject_name = tk.subject_name;
    sess.type = tk.type;
    sess.day_index = best_day;
    sess.date = day.date;
    sess.start_minute = start_min;
    sess.end_minute = start_min + dur_min;
    sess.allocated_hours = tk.estimated_duration_hours;
    sess.expected_benefit = tk.expected_benefit;
    sess.completed = false;
    sess.rationale = tk.rationale;

    day.sessions.push_back(std::move(sess));
    day.hours_allocated += tk.estimated_duration_hours;
    concept_last_end[tk.concept_id] = {best_day, start_min + dur_min};
    placed[static_cast<size_t>(best_idx)] = true;
    placed_task_ids.insert(tk.task_id);
  }

  for (size_t ti = 0; ti < tasks.size(); ++ti) {
    if (!placed[ti] && !tasks[ti].completed) {
      unscheduled.push_back(tasks[ti]);
    }
  }
  (void)analysis_map;
}

ConstraintCheckResult SchedulingEngine::validateSchedule(
    const StudySchedule &schedule,
    const AvailabilityConfig &availability) const {
  ConstraintCheckResult res;
  std::unordered_set<std::string> seen_tasks;
  std::unordered_map<std::string, std::pair<int, int>> first_learn_pos;
  std::unordered_map<std::string, std::pair<int, int>> last_learn_pos;

  for (const auto &day : schedule.days) {
    if (day.is_rest_day && !day.sessions.empty()) {
      bool any_uncompleted = false;
      for (const auto &s : day.sessions) {
        if (!s.completed) {
          any_uncompleted = true;
        }
      }
      if (any_uncompleted) {
        res.valid = false;
        res.violations.push_back("Rest day " + std::to_string(day.day_number) +
                                 " has uncompleted scheduled sessions.");
      }
    }

    double sum_h = 0.0;
    std::vector<std::pair<int, int>> intervals;
    for (const auto &s : day.sessions) {
      sum_h += s.allocated_hours;
      intervals.emplace_back(s.start_minute, s.end_minute);
      if (!seen_tasks.insert(s.task_id).second) {
        res.valid = false;
        res.violations.push_back("Duplicate task placement: " + s.task_id);
      }
      if (s.type != TaskType::Revision) {
        auto pos = std::make_pair(day.day_index, s.end_minute);
        if (first_learn_pos.count(s.concept_id) == 0 || pos < first_learn_pos[s.concept_id]) {
          first_learn_pos[s.concept_id] = pos;
        }
        if (last_learn_pos.count(s.concept_id) == 0 || pos > last_learn_pos[s.concept_id]) {
          last_learn_pos[s.concept_id] = pos;
        }
      }
    }

    if (!day.is_rest_day && sum_h > day.capacity_hours + 1e-4) {
      res.valid = false;
      res.violations.push_back("Daily capacity exceeded on day " +
                               std::to_string(day.day_number));
    }

    std::sort(intervals.begin(), intervals.end());
    for (size_t i = 1; i < intervals.size(); ++i) {
      if (intervals[i].first < intervals[i - 1].second) {
        res.valid = false;
        res.violations.push_back("Overlapping sessions on day " +
                                 std::to_string(day.day_number));
        break;
      }
    }
  }

  // Check revision ordering (cannot occur before learning of same concept in same schedule)
  for (const auto &day : schedule.days) {
    for (const auto &s : day.sessions) {
      if (s.type == TaskType::Revision) {
        auto it = first_learn_pos.find(s.concept_id);
        if (it != first_learn_pos.end()) {
          auto rev_pos = std::make_pair(day.day_index, s.start_minute);
          if (rev_pos < it->second) {
            res.valid = false;
            res.violations.push_back("Revision scheduled before initial learning for " +
                                     s.concept_id);
          }
        }
      }
    }
  }
  (void)availability;
  return res;
}

ObjectiveBreakdown SchedulingEngine::evaluateObjective(
    const StudySchedule &schedule,
    const AvailabilityConfig &availability,
    const std::unordered_map<std::string, ConceptAnalysis> &analysis_map) const {
  ObjectiveBreakdown obj;
  std::vector<double> daily_loads;
  int subject_switches = 0;
  int short_sessions = 0;

  std::unordered_map<std::string, std::vector<int>> revision_days;

  for (const auto &day : schedule.days) {
    if (!day.is_rest_day) {
      daily_loads.push_back(day.hours_allocated);
      if (day.hours_allocated > day.capacity_hours + 1e-6) {
        obj.overload_penalty += (day.hours_allocated - day.capacity_hours) * 2.0;
      }
    }

    std::string prev_sub;
    for (const auto &s : day.sessions) {
      if (s.type == TaskType::Revision) {
        obj.revision_value += s.expected_benefit;
        revision_days[s.concept_id].push_back(day.day_index);
      } else {
        obj.learning_value += s.expected_benefit;
      }

      auto ait = analysis_map.find(s.concept_id);
      if (ait != analysis_map.end()) {
        // Modest reward for scheduling before planning horizon ends
        obj.deadline_value += 0.05 * ait->second.academic_importance;
      }

      if (!prev_sub.empty() && prev_sub != s.subject_id) {
        ++subject_switches;
      }
      prev_sub = s.subject_id;
      if (s.allocated_hours < availability.min_session_hours + 0.01) {
        ++short_sessions;
      }
    }
  }

  obj.fragmentation_penalty = 0.04 * static_cast<double>(subject_switches) +
                              0.02 * static_cast<double>(short_sessions);

  if (!daily_loads.empty()) {
    double mean = std::accumulate(daily_loads.begin(), daily_loads.end(), 0.0) /
                  static_cast<double>(daily_loads.size());
    double sq = 0.0;
    for (double l : daily_loads) {
      double d = l - mean;
      sq += d * d;
    }
    obj.imbalance_penalty =
        0.05 * std::sqrt(sq / static_cast<double>(daily_loads.size()));
  }

  for (const auto &kv : revision_days) {
    if (kv.second.size() > 1) {
      auto sorted = kv.second;
      std::sort(sorted.begin(), sorted.end());
      for (size_t i = 1; i < sorted.size(); ++i) {
        if (sorted[i] - sorted[i - 1] < 2) {
          obj.spacing_penalty += 0.15;
        }
      }
    }
  }

  obj.total_score = obj.learning_value + obj.revision_value + obj.deadline_value -
                    obj.overload_penalty - obj.fragmentation_penalty -
                    obj.imbalance_penalty - obj.spacing_penalty;
  return obj;
}

int SchedulingEngine::runLocalOptimization(
    StudySchedule &schedule,
    const AvailabilityConfig &avail,
    const std::unordered_map<std::string, ConceptAnalysis> &analysis_map,
    int min_day_index) const {
  int improvements = 0;
  ObjectiveBreakdown current_obj = evaluateObjective(schedule, avail, analysis_map);

  auto recomputeDayTimes = [&](ScheduleDay &day) {
    double h = 0.0;
    int cursor = 9 * 60;
    int break_min = static_cast<int>(std::round(avail.break_hours * 60.0));
    for (auto &s : day.sessions) {
      if (s.completed) {
        cursor = std::max(cursor, s.end_minute + break_min);
      } else {
        int dur = std::max(15, static_cast<int>(std::round(s.allocated_hours * 60.0)));
        s.start_minute = cursor;
        s.end_minute = cursor + dur;
        s.day_index = day.day_index;
        s.date = day.date;
        cursor = s.end_minute + break_min;
      }
      h += s.allocated_hours;
    }
    day.hours_allocated = h;
  };

  int candidate_checks = 0;
  constexpr int kMaxCandidateChecks = 2000;

  for (int iter = 0; iter < cfg_.max_local_opt_iterations &&
                     candidate_checks < kMaxCandidateChecks;
       ++iter) {
    bool improved_this_pass = false;

    // Move uncompleted sessions from overloaded/fragmented days to underloaded valid days
    for (size_t d_from = static_cast<size_t>(min_day_index);
         d_from < schedule.days.size() && !improved_this_pass &&
         candidate_checks < kMaxCandidateChecks;
         ++d_from) {
      if (schedule.days[d_from].is_rest_day || schedule.days[d_from].sessions.empty()) {
        continue;
      }
      for (size_t si = 0;
           si < schedule.days[d_from].sessions.size() && !improved_this_pass &&
           candidate_checks < kMaxCandidateChecks;
           ++si) {
        if (schedule.days[d_from].sessions[si].completed) {
          continue;
        }
        double dur = schedule.days[d_from].sessions[si].allocated_hours;

        for (size_t d_to = static_cast<size_t>(min_day_index);
             d_to < schedule.days.size() &&
             candidate_checks < kMaxCandidateChecks;
             ++d_to) {
          if (d_to == d_from || schedule.days[d_to].is_rest_day) {
            continue;
          }
          if (schedule.days[d_to].hours_allocated + dur >
              schedule.days[d_to].capacity_hours + 1e-6) {
            continue;
          }

          ++candidate_checks;
          auto orig_from = schedule.days[d_from];
          auto orig_to = schedule.days[d_to];

          ScheduledSession moved = schedule.days[d_from].sessions[si];
          schedule.days[d_from].sessions.erase(
              schedule.days[d_from].sessions.begin() + static_cast<std::ptrdiff_t>(si));
          schedule.days[d_to].sessions.push_back(moved);
          recomputeDayTimes(schedule.days[d_from]);
          recomputeDayTimes(schedule.days[d_to]);

          bool accepted = false;
          if (validateSchedule(schedule, avail).valid) {
            ObjectiveBreakdown cand_obj =
                evaluateObjective(schedule, avail, analysis_map);
            if (cand_obj.total_score > current_obj.total_score + 1e-5) {
              current_obj = cand_obj;
              ++improvements;
              improved_this_pass = true;
              accepted = true;
            }
          }
          if (!accepted) {
            schedule.days[d_from] = std::move(orig_from);
            schedule.days[d_to] = std::move(orig_to);
          } else {
            break;
          }
        }
      }
    }

    if (!improved_this_pass) {
      break;
    }
  }

  return improvements;
}

StudySchedule SchedulingEngine::generateSchedule(
    const SyllabusRegistry &registry,
    const StudentProfile &profile,
    const std::unordered_map<std::string, ConceptKnowledgeState> &states,
    const std::string &triggering_event,
    const std::string &event_id) const {
  StudySchedule sched;
  sched.student_id = profile.student_id;
  sched.syllabus_id = profile.target_syllabus_id;
  sched.version = 1;
  sched.created_at = nowIsoTimestamp();
  sched.schedule_id = "sched-" + profile.student_id + "-v1";
  sched.triggering_event = triggering_event;
  sched.event_id = event_id;

  sched.concept_analyses = analyzeSyllabusConcepts(
      registry, profile.target_syllabus_id, profile, states);

  std::unordered_map<std::string, ConceptAnalysis> analysis_map;
  for (const auto &ca : sched.concept_analyses) {
    analysis_map[ca.concept_id] = ca;
    sched.feasibility.required_learning_hours += ca.required_learning_hours;
    sched.feasibility.required_revision_hours += ca.required_revision_hours;
  }
  sched.feasibility.total_required_hours =
      sched.feasibility.required_learning_hours +
      sched.feasibility.required_revision_hours;

  sched.days = buildEmptyDays(profile.availability);
  for (const auto &d : sched.days) {
    sched.feasibility.total_available_hours += d.capacity_hours;
  }

  const auto coverable_analyses = selectCoverableAnalyses(
      registry, profile.target_syllabus_id, sched.concept_analyses,
      sched.feasibility.total_available_hours);
  auto tasks = generateTasks(registry, profile.target_syllabus_id, profile,
                             states, coverable_analyses);
  runGreedyAllocation(sched.days, tasks, sched.unscheduled_tasks, analysis_map,
                      profile.availability, 0);

  int opt_improvements =
      runLocalOptimization(sched, profile.availability, analysis_map, 0);

  for (const auto &d : sched.days) {
    for (const auto &s : d.sessions) {
      sched.feasibility.allocated_hours += s.allocated_hours;
      sched.subject_hours[s.subject_name] += s.allocated_hours;
    }
  }

  double req = sched.feasibility.total_required_hours;
  double avail_h = sched.feasibility.total_available_hours;
  sched.feasibility.shortfall_hours = std::max(0.0, req - avail_h);
  sched.feasibility.feasibility_ratio =
      (req > 1e-6) ? std::min(1.0, avail_h / req) : 1.0;
  sched.feasibility.is_feasible = (sched.feasibility.shortfall_hours <= 1e-4);
  if (sched.feasibility.is_feasible) {
    sched.feasibility.summary =
        "Available study capacity covers 100% of estimated learning and revision workload.";
  } else {
    std::ostringstream oss;
    oss << std::fixed << std::setprecision(1)
        << "Workload shortfall of " << sched.feasibility.shortfall_hours
        << "h (" << (sched.feasibility.feasibility_ratio * 100.0)
        << "% of required " << req
        << "h fits into available " << avail_h
        << "h). Highest-marginal-benefit concepts prioritized.";
    sched.feasibility.summary = oss.str();
  }

  sched.objective = evaluateObjective(sched, profile.availability, analysis_map);
  sched.objective.local_opt_improvements = opt_improvements;
  sched.validation = validateSchedule(sched, profile.availability);
  sched.diff.new_sessions = static_cast<int>(
      std::accumulate(sched.days.begin(), sched.days.end(), size_t{0},
                      [](size_t acc, const ScheduleDay &d) {
                        return acc + d.sessions.size();
                      }));
  sched.diff.explanation = "Generated initial adaptive schedule using two-stage "
                           "greedy marginal utility + local optimization.";
  return sched;
}

StudySchedule SchedulingEngine::recalculateSchedule(
    const SyllabusRegistry &registry,
    const StudentProfile &profile,
    const std::unordered_map<std::string, ConceptKnowledgeState> &states,
    const StudySchedule &previous_schedule,
    int current_day_index,
    const std::string &triggering_event,
    const std::string &event_id) const {
  StudySchedule sched;
  sched.student_id = profile.student_id;
  sched.syllabus_id = profile.target_syllabus_id;
  sched.version = previous_schedule.version + 1;
  sched.previous_version = previous_schedule.version;
  sched.created_at = nowIsoTimestamp();
  sched.schedule_id = "sched-" + profile.student_id + "-v" + std::to_string(sched.version);
  sched.triggering_event = triggering_event;
  sched.event_id = event_id;

  sched.concept_analyses = analyzeSyllabusConcepts(
      registry, profile.target_syllabus_id, profile, states);

  std::unordered_map<std::string, ConceptAnalysis> analysis_map;
  for (const auto &ca : sched.concept_analyses) {
    analysis_map[ca.concept_id] = ca;
    sched.feasibility.required_learning_hours += ca.required_learning_hours;
    sched.feasibility.required_revision_hours += ca.required_revision_hours;
  }
  sched.feasibility.total_required_hours =
      sched.feasibility.required_learning_hours +
      sched.feasibility.required_revision_hours;

  sched.days = buildEmptyDays(profile.availability);

  // Preserve completed historical sessions immutably!
  std::unordered_set<std::string> completed_task_ids;
  int preserved_count = 0;
  int removed_future = 0;

  for (const auto &prev_day : previous_schedule.days) {
    for (const auto &prev_s : prev_day.sessions) {
      if (prev_s.completed) {
        if (prev_day.day_index >= 0 &&
            static_cast<size_t>(prev_day.day_index) < sched.days.size()) {
          sched.days[static_cast<size_t>(prev_day.day_index)].sessions.push_back(prev_s);
          sched.days[static_cast<size_t>(prev_day.day_index)].hours_allocated +=
              prev_s.allocated_hours;
          completed_task_ids.insert(prev_s.task_id);
          ++preserved_count;
        }
      } else {
        ++removed_future;
      }
    }
  }

  for (const auto &d : sched.days) {
    sched.feasibility.total_available_hours += d.capacity_hours;
  }

  int min_future_day = std::max(0, current_day_index);
  double future_available_hours = 0.0;
  for (size_t di = static_cast<size_t>(min_future_day); di < sched.days.size(); ++di) {
    if (!sched.days[di].is_rest_day) {
      future_available_hours +=
          std::max(0.0, sched.days[di].capacity_hours - sched.days[di].hours_allocated);
    }
  }
  const auto coverable_analyses = selectCoverableAnalyses(
      registry, profile.target_syllabus_id, sched.concept_analyses,
      future_available_hours);
  auto tasks = generateTasks(registry, profile.target_syllabus_id, profile,
                             states, coverable_analyses);
  for (auto &tk : tasks) {
    if (completed_task_ids.count(tk.task_id) > 0) {
      tk.completed = true;
    }
  }

  runGreedyAllocation(sched.days, tasks, sched.unscheduled_tasks, analysis_map,
                      profile.availability, min_future_day);
  int opt_improvements = runLocalOptimization(
      sched, profile.availability, analysis_map, min_future_day);

  // Flag newly added future sessions after recalibration
  int total_sessions = 0;
  for (auto &d : sched.days) {
    for (auto &s : d.sessions) {
      if (!s.completed) {
        s.recalibrated = true;
      }
      sched.feasibility.allocated_hours += s.allocated_hours;
      sched.subject_hours[s.subject_name] += s.allocated_hours;
      ++total_sessions;
    }
  }

  double req = sched.feasibility.total_required_hours;
  double avail_h = sched.feasibility.total_available_hours;
  sched.feasibility.shortfall_hours = std::max(0.0, req - avail_h);
  sched.feasibility.feasibility_ratio =
      (req > 1e-6) ? std::min(1.0, avail_h / req) : 1.0;
  sched.feasibility.is_feasible = (sched.feasibility.shortfall_hours <= 1e-4);
  if (sched.feasibility.is_feasible) {
    sched.feasibility.summary =
        "Recalibrated schedule fits within available remaining capacity.";
  } else {
    std::ostringstream oss;
    oss << std::fixed << std::setprecision(1)
        << "Recalibrated schedule has " << sched.feasibility.shortfall_hours
        << "h shortfall (" << (sched.feasibility.feasibility_ratio * 100.0)
        << "% of required workload fits).";
    sched.feasibility.summary = oss.str();
  }

  sched.objective = evaluateObjective(sched, profile.availability, analysis_map);
  sched.objective.local_opt_improvements = opt_improvements;
  sched.validation = validateSchedule(sched, profile.availability);
  sched.diff.preserved_completed_sessions = preserved_count;
  sched.diff.removed_future_sessions = removed_future;
  sched.diff.new_sessions = total_sessions - preserved_count;
  sched.diff.explanation =
      "Recalculated future schedule from day " + std::to_string(min_future_day + 1) +
      " on event '" + triggering_event + "'; preserved " +
      std::to_string(preserved_count) + " completed session(s).";
  return sched;
}

} // namespace studify
