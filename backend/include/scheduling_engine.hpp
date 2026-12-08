#ifndef SCHEDULING_ENGINE_HPP
#define SCHEDULING_ENGINE_HPP

#include "studify_types.hpp"
#include "syllabus_loader.hpp"
#include <string>
#include <unordered_map>
#include <vector>

namespace studify {

struct EngineConfig {
  double uncertainty_gamma = 0.35;      // D* = min(1, D + gamma * U)
  double deadline_eta = 0.75;           // U_deadline = 1 + eta * max(0, (T_ref - T)/T_ref)
  double deadline_ref_days = 30.0;      // T_ref
  double provisional_k = 0.18;          // conservative fallback when sparse observations
  double default_target_mastery = 0.85; // M*
  double min_retention_threshold = 0.80;// R_min
  double retention_gain_a = 0.45;       // S' = S * (1 + a*q - b*(1-q))
  double retention_loss_b = 0.35;
  double prereq_mastery_threshold = 0.50;
  int max_local_opt_iterations = 200;
};

class SchedulingEngine {
public:
  explicit SchedulingEngine(EngineConfig cfg = {});

  // 1. Beta Mastery Estimation
  static double computeEvidenceWeight(const AssessmentRecord &rec);
  static void updateMasteryFromAssessment(ConceptKnowledgeState &state,
                                          const AssessmentRecord &rec);
  static double computeMasteryVariance(double alpha, double beta);
  static double computeUncertainty(double alpha, double beta);

  // 2. Learning Curve & Required Time
  void updateLearningRateFromObservations(ConceptKnowledgeState &state) const;
  static double computeRequiredLearningHours(double current_mastery,
                                             double target_mastery,
                                             double learning_rate_k);

  // 3. Retention & Revision
  static double computeRetention(double days_elapsed, double stability_days);
  double computeRevisionDueDays(double stability_days) const;
  void updateRetentionFromRevision(ConceptKnowledgeState &state,
                                   const RevisionRecord &rev) const;
  void recordStudySession(ConceptKnowledgeState &state,
                          const StudySessionRecord &session) const;

  // 4. Concept-Level Analysis & Task Generation
  std::vector<ConceptAnalysis> analyzeSyllabusConcepts(
      const SyllabusRegistry &registry,
      const std::string &syllabus_id,
      const StudentProfile &profile,
      const std::unordered_map<std::string, ConceptKnowledgeState> &states) const;

  std::vector<StudyTask> generateTasks(
      const SyllabusRegistry &registry,
      const std::string &syllabus_id,
      const StudentProfile &profile,
      const std::unordered_map<std::string, ConceptKnowledgeState> &states,
      const std::vector<ConceptAnalysis> &analyses) const;

  // 5. Hybrid Two-Stage Scheduler (Greedy + Local Optimization)
  StudySchedule generateSchedule(
      const SyllabusRegistry &registry,
      const StudentProfile &profile,
      const std::unordered_map<std::string, ConceptKnowledgeState> &states,
      const std::string &triggering_event = "INITIAL_GENERATION",
      const std::string &event_id = "") const;

  StudySchedule recalculateSchedule(
      const SyllabusRegistry &registry,
      const StudentProfile &profile,
      const std::unordered_map<std::string, ConceptKnowledgeState> &states,
      const StudySchedule &previous_schedule,
      int current_day_index,
      const std::string &triggering_event,
      const std::string &event_id = "") const;

  // 6. Hard-Constraint Validation & Objective Evaluation
  ConstraintCheckResult validateSchedule(
      const StudySchedule &schedule,
      const AvailabilityConfig &availability) const;

  ObjectiveBreakdown evaluateObjective(
      const StudySchedule &schedule,
      const AvailabilityConfig &availability,
      const std::unordered_map<std::string, ConceptAnalysis> &analysis_map) const;

private:
  EngineConfig cfg_;

  std::vector<ScheduleDay> buildEmptyDays(const AvailabilityConfig &avail) const;
  void runGreedyAllocation(
      std::vector<ScheduleDay> &days,
      std::vector<StudyTask> &tasks,
      std::vector<StudyTask> &unscheduled,
      const std::unordered_map<std::string, ConceptAnalysis> &analysis_map,
      const AvailabilityConfig &avail,
      int min_day_index) const;

  int runLocalOptimization(
      StudySchedule &schedule,
      const AvailabilityConfig &avail,
      const std::unordered_map<std::string, ConceptAnalysis> &analysis_map,
      int min_day_index) const;
};

} // namespace studify

#endif // SCHEDULING_ENGINE_HPP
