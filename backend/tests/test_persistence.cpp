#include "persistence.hpp"
#include <filesystem>
#include <gtest/gtest.h>

namespace fs = std::filesystem;
using namespace studify;
using namespace studify::persistence;

TEST(PersistenceTest, RoundTripAcrossReopenAndSchemaVersion) {
  const std::string db_path = "/tmp/studify_test_persistence.db";
  fs::remove(db_path);
  fs::remove(db_path + "-wal");
  fs::remove(db_path + "-shm");

  {
    SqlitePersistenceStore store(db_path);
    EXPECT_TRUE(store.isHealthy());
    EXPECT_EQ(store.getSchemaVersion(), SqlitePersistenceStore::kCurrentSchemaVersion);

    StudentProfile p;
    p.student_id = "stu-persist";
    p.name = "Riya Sen";
    p.email = "riya@studify.local";
    p.target_syllabus_id = "jee";
    p.availability.planning_days = 21;
    p.availability.default_daily_hours = 5.5;
    store.upsertStudent(p);

    ConceptKnowledgeState st{"stu-persist", "phy-kin-vectors"};
    st.alpha = 5.0;
    st.beta = 2.0;
    st.mastery = 5.0 / 7.0;
    st.observations.push_back({1.5, 0.65, 1.0, "2026-12-08T00:00:00Z"});
    store.upsertState(st);

    StudySchedule sched;
    sched.schedule_id = "sched-stu-persist-v1";
    sched.student_id = "stu-persist";
    sched.syllabus_id = "jee";
    sched.version = 1;
    sched.feasibility.total_required_hours = 12.0;
    sched.feasibility.total_available_hours = 20.0;
    ScheduleDay d;
    d.day_number = 1;
    d.day_index = 0;
    d.date = "2026-12-08";
    d.capacity_hours = 5.5;
    d.hours_allocated = 1.5;
    ScheduledSession ss;
    ss.session_id = "sess-1";
    ss.task_id = "task-1";
    ss.concept_id = "phy-kin-vectors";
    ss.allocated_hours = 1.5;
    d.sessions.push_back(ss);
    sched.days.push_back(d);
    store.saveSchedule(sched);
    EXPECT_TRUE(store.updateSessionCompletion("stu-persist", 1, "sess-1", true));
  }

  // Reopen DB to verify durability across restart
  {
    SqlitePersistenceStore reopened(db_path);
    auto p = reopened.getStudent("stu-persist");
    ASSERT_TRUE(p.has_value());
    EXPECT_EQ(p->name, "Riya Sen");
    EXPECT_DOUBLE_EQ(p->availability.default_daily_hours, 5.5);

    auto st = reopened.getState("stu-persist", "phy-kin-vectors");
    ASSERT_TRUE(st.has_value());
    EXPECT_NEAR(st->mastery, 5.0 / 7.0, 1e-6);
    EXPECT_EQ(st->observations.size(), 1u);

    auto sched = reopened.getLatestSchedule("stu-persist");
    ASSERT_TRUE(sched.has_value());
    ASSERT_EQ(sched->days.size(), 1u);
    ASSERT_EQ(sched->days[0].sessions.size(), 1u);
    EXPECT_TRUE(sched->days[0].sessions[0].completed);
  }

  fs::remove(db_path);
  fs::remove(db_path + "-wal");
  fs::remove(db_path + "-shm");
}
