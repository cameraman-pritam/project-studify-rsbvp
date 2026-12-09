#include "scheduling_engine.hpp"
#include "syllabus_loader.hpp"
#include <cmath>
#include <gtest/gtest.h>

using namespace studify;

namespace {

SyllabusDef buildTestSyllabus() {
  SyllabusDef syl;
  syl.id = "test-syl";
  syl.name = "Test Curriculum";
  syl.board = "CBSE";

  SubjectDef sub1{"sub-phy", "Physics", "Physics", "042", 70.0, {}};
  ChapterDef ch1{"ch-kin", "Kinematics", "1", "theory", 15.0, 0.8, 0.8, {}};
  ch1.topics.push_back({"tp-1", "Motion", "theory", {
      {"c-vec", "Vectors", "theory", {}, {"Resolve vectors"}, 0.85, 0.85},
      {"c-proj", "Projectile Motion", "theory", {"c-vec"}, {"Compute range"}, 0.75, 0.75},
      {"c-rot", "Rotational Dynamics", "theory", {"c-proj"}, {"Compute torque"}, 0.90, 0.90},
  }});
  sub1.chapters.push_back(std::move(ch1));

  SubjectDef sub2{"sub-math", "Mathematics", "Mathematics", "041", 80.0, {}};
  ChapterDef ch2{"ch-calc", "Calculus", "2", "theory", 20.0, 0.9, 0.9, {}};
  ch2.topics.push_back({"tp-2", "Derivatives", "theory", {
      {"c-lim", "Limits", "theory", {}, {"Evaluate limits"}, 0.70, 0.70},
      {"c-der", "Derivatives", "theory", {"c-lim"}, {"Differentiate"}, 0.95, 0.95},
  }});
  sub2.chapters.push_back(std::move(ch2));

  syl.subjects = {std::move(sub1), std::move(sub2)};
  return syl;
}

} // namespace

TEST(SchedulingEngineTest, BetaMasteryAndEvidenceWeighting) {
  ConceptKnowledgeState st{"s1", "c-vec"};
  EXPECT_NEAR(st.mastery, 0.5, 1e-6);
  double u_prior = st.uncertainty;

  AssessmentRecord rec1;
  rec1.concept_id = "c-vec";
  rec1.marks_obtained = 9.0;
  rec1.max_marks = 10.0;
  rec1.total_questions = 5;
  rec1.independent_questions = 5;
  rec1.concept_coverage = 1.0;
  rec1.reliability = 1.0;

  SchedulingEngine::updateMasteryFromAssessment(st, rec1);
  EXPECT_GT(st.mastery, 0.5);
  EXPECT_LT(st.uncertainty, u_prior);

  // Correlated questions should NOT receive larger weight than independent ones
  AssessmentRecord indep = rec1;
  indep.total_questions = 10;
  indep.independent_questions = 10;
  AssessmentRecord corr = rec1;
  corr.total_questions = 10;
  corr.independent_questions = 2;
  EXPECT_GT(SchedulingEngine::computeEvidenceWeight(indep),
            SchedulingEngine::computeEvidenceWeight(corr));
}

TEST(SchedulingEngineTest, LearningCurveAndRetentionMath) {
  SchedulingEngine engine;
  ConceptKnowledgeState st{"s1", "c-lim"};
  st.observations = {
      {0.0, 0.20, 1.0, "2026-12-01"},
      {2.0, 0.46, 1.0, "2026-12-02"},
      {4.0, 0.64, 1.0, "2026-12-03"},
  };
  engine.updateLearningRateFromObservations(st);
  EXPECT_TRUE(st.learning_rate_known);
  EXPECT_NEAR(st.learning_rate_k, 0.20, 0.03);

  double h_req = SchedulingEngine::computeRequiredLearningHours(0.40, 0.85, 0.20);
  EXPECT_NEAR(h_req, 5.0 * std::log(4.0), 1e-4);

  // Retention & due interval
  EXPECT_NEAR(SchedulingEngine::computeRetention(5.0, 5.0), std::exp(-1.0), 1e-6);
  double due = engine.computeRevisionDueDays(10.0);
  EXPECT_NEAR(due, -10.0 * std::log(0.80), 1e-5);
}

TEST(SchedulingEngineTest, ScheduleConstraintsShortfallAndRecalibration) {
  SyllabusRegistry reg;
  std::string err;
  ASSERT_TRUE(reg.registerSyllabus(buildTestSyllabus(), &err)) << err;

  SchedulingEngine engine;
  StudentProfile prof;
  prof.student_id = "stu-test";
  prof.target_syllabus_id = "test-syl";
  prof.availability.planning_days = 10;
  prof.availability.default_daily_hours = 3.0;
  prof.availability.off_days_per_week = 1;
  prof.availability.subject_deadlines_days["sub-math"] = 6.0;

  std::unordered_map<std::string, ConceptKnowledgeState> states;
  ConceptKnowledgeState s_vec{"stu-test", "c-vec"};
  s_vec.alpha = 8.0;
  s_vec.beta = 2.0;
  s_vec.mastery = 0.80;
  s_vec.first_pass_completed = true;
  s_vec.days_since_last_retrieval = 4.0; // triggers revision
  states["c-vec"] = s_vec;

  auto sched = engine.generateSchedule(reg, prof, states);
  EXPECT_TRUE(sched.validation.valid);
  EXPECT_TRUE(sched.validation.violations.empty());
  EXPECT_GT(sched.feasibility.total_required_hours, 0.0);
  EXPECT_GT(sched.feasibility.allocated_hours, 0.0);

  // Verify shortfall reported honestly when capacity is tiny
  StudentProfile tight = prof;
  tight.availability.planning_days = 2;
  tight.availability.default_daily_hours = 1.0;
  auto tight_sched = engine.generateSchedule(reg, tight, states);
  EXPECT_FALSE(tight_sched.feasibility.is_feasible);
  EXPECT_GT(tight_sched.feasibility.shortfall_hours, 0.0);
  EXPECT_LT(tight_sched.feasibility.feasibility_ratio, 1.0);

  // Mark a session completed and verify recalculation preserves it
  ASSERT_FALSE(sched.days[0].sessions.empty());
  sched.days[0].sessions[0].completed = true;
  std::string preserved_id = sched.days[0].sessions[0].session_id;

  AssessmentRecord low_score;
  low_score.concept_id = "c-lim";
  low_score.marks_obtained = 1.0;
  low_score.max_marks = 10.0;
  SchedulingEngine::updateMasteryFromAssessment(states["c-lim"], low_score);

  auto recal = engine.recalculateSchedule(reg, prof, states, sched, 1, "TEST_SUBMITTED");
  EXPECT_EQ(recal.version, 2);
  EXPECT_TRUE(recal.validation.valid);
  EXPECT_GE(recal.diff.preserved_completed_sessions, 1);

  bool found_preserved = false;
  for (const auto &s : recal.days[0].sessions) {
    if (s.session_id == preserved_id && s.completed) {
      found_preserved = true;
    }
  }
  EXPECT_TRUE(found_preserved);
}

TEST(SchedulingEngineTest, RejectsCyclicPrerequisites) {
  SyllabusDef bad;
  bad.id = "bad-dag";
  bad.name = "Bad";
  SubjectDef sub{"s", "S", "Physics", "01", 100.0, {}};
  ChapterDef ch{"c", "C", "1", "theory", 10.0, 0.5, 0.5, {}};
  ch.topics.push_back({"t", "T", "theory", {
      {"a", "A", "theory", {"b"}, {}, 0.5, 0.5},
      {"b", "B", "theory", {"a"}, {}, 0.5, 0.5},
  }});
  sub.chapters.push_back(std::move(ch));
  bad.subjects.push_back(std::move(sub));

  SyllabusRegistry reg;
  std::string err;
  EXPECT_FALSE(reg.registerSyllabus(bad, &err));
  EXPECT_FALSE(err.empty());
}

TEST(SchedulingEngineTest, SubjectFilterAndPriorityImportanceNormalization) {
  auto full = buildTestSyllabus();
  auto filtered = SyllabusRegistry::filterSyllabusSubjects(full, {"Mathematics"});
  ASSERT_EQ(filtered.subjects.size(), 1u);
  EXPECT_EQ(filtered.subjects[0].name, "Mathematics");

  SyllabusRegistry reg;
  ASSERT_TRUE(reg.registerSyllabus(filtered));
  SchedulingEngine engine;
  StudentProfile prof;
  prof.student_id = "norm-stu";
  prof.target_syllabus_id = "test-syl";
  auto sched = engine.generateSchedule(reg, prof, {});
  ASSERT_FALSE(sched.concept_analyses.empty());
  for (const auto &ca : sched.concept_analyses) {
    EXPECT_GE(ca.normalized_priority_importance, 0.0);
    EXPECT_LE(ca.normalized_priority_importance, 1.0);
  }
}

TEST(SchedulingEngineTest, DropsPracticalsPrunesLowImportanceAndWeightsDailyHours) {
  SyllabusDef syl;
  syl.id = "prune-test";
  syl.name = "Prune & Weight Test";

  SubjectDef phys{"phys", "Physics", "Physics", "042", 70.0, {}};
  ChapterDef ch_core{"ch-core", "Core Theory", "1", "theory", 50.0, 0.9, 0.9, {}};
  ch_core.topics.push_back({"tp-core", "Electrostatics", "theory", {
      {"c-high", "Gauss Law Core", "theory", {}, {"Apply Gauss law"}, 0.95, 0.95},
      {"c-med", "Electric Dipole", "theory", {}, {"Compute torque"}, 0.50, 0.50},
      {"c-low", "Minor Appendix Note", "theory", {}, {"Read note"}, 0.10, 0.10},
  }});
  phys.chapters.push_back(std::move(ch_core));

  ChapterDef ch_prac{"ch-prac", "Lab Activities & Practicals (30 Marks)", "2", "practical", 30.0, 0.9, 0.9, {}};
  ch_prac.topics.push_back({"tp-prac", "Lab Work", "practical", {
      {"c-lab", "Any 10 Lab Activities & Viva", "practical", {}, {"Perform lab"}, 0.9, 0.9},
  }});
  phys.chapters.push_back(std::move(ch_prac));
  syl.subjects.push_back(std::move(phys));

  SyllabusRegistry reg;
  ASSERT_TRUE(reg.registerSyllabus(syl));

  SchedulingEngine engine;
  StudentProfile prof;
  prof.student_id = "prune-stu";
  prof.target_syllabus_id = "prune-test";
  prof.availability.planning_days = 2;
  prof.availability.off_days_per_week = 0;
  prof.availability.default_daily_hours = 4.0; // 8h total, insufficient for all 3 concepts (~20h)

  auto sched = engine.generateSchedule(reg, prof, {});

  // 1. Practical/activity concept must be completely dropped
  for (const auto &ca : sched.concept_analyses) {
    EXPECT_NE(ca.concept_id, "c-lab");
  }
  for (const auto &d : sched.days) {
    for (const auto &s : d.sessions) {
      EXPECT_NE(s.concept_id, "c-lab");
      EXPECT_NE(s.type, TaskType::PracticalWork);
    }
  }

  // 2. When time is insufficient, high-importance concepts are kept & low-importance dropped
  double high_hours = 0.0;
  double low_hours = 0.0;
  for (const auto &d : sched.days) {
    for (const auto &s : d.sessions) {
      if (s.concept_id == "c-high") high_hours += s.allocated_hours;
      if (s.concept_id == "c-low") low_hours += s.allocated_hours;
    }
  }
  EXPECT_GT(high_hours, 0.0);
  EXPECT_EQ(low_hours, 0.0);

  // 3. With ample time, daily high-importance session duration > low-importance session duration
  prof.availability.planning_days = 10;
  prof.availability.default_daily_hours = 6.0;
  auto ample = engine.generateSchedule(reg, prof, {});
  double max_high_sess = 0.0;
  double max_low_sess = 0.0;
  for (const auto &d : ample.days) {
    for (const auto &s : d.sessions) {
      if (s.concept_id == "c-high" && s.type != TaskType::Assessment) {
        max_high_sess = std::max(max_high_sess, s.allocated_hours);
      }
      if (s.concept_id == "c-low" && s.type != TaskType::Assessment) {
        max_low_sess = std::max(max_low_sess, s.allocated_hours);
      }
    }
  }
  EXPECT_GT(max_high_sess, max_low_sess);
}
