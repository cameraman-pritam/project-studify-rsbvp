#ifndef STUDIFY_PERSISTENCE_HPP
#define STUDIFY_PERSISTENCE_HPP

#include "studify_types.hpp"
#include <memory>
#include <mutex>
#include <optional>
#include <string>
#include <unordered_map>
#include <vector>

struct sqlite3;

namespace studify::persistence {

// ============================================================================
// Abstract Repository Interfaces (Oracle-ready migration boundary)
// ============================================================================

class StudentRepository {
public:
  virtual ~StudentRepository() = default;
  virtual void upsertStudent(const StudentProfile &profile) = 0;
  virtual std::optional<StudentProfile> getStudent(const std::string &student_id) = 0;
  virtual std::vector<StudentProfile> listStudents() = 0;
};

class KnowledgeStateRepository {
public:
  virtual ~KnowledgeStateRepository() = default;
  virtual void upsertState(const ConceptKnowledgeState &state) = 0;
  virtual std::optional<ConceptKnowledgeState> getState(const std::string &student_id,
                                                        const std::string &concept_id) = 0;
  virtual std::unordered_map<std::string, ConceptKnowledgeState>
  getAllStates(const std::string &student_id) = 0;
};

class AssessmentRepository {
public:
  virtual ~AssessmentRepository() = default;
  virtual void addAssessment(const AssessmentRecord &record) = 0;
  virtual std::vector<AssessmentRecord> listAssessments(const std::string &student_id,
                                                        int limit = 100) = 0;
};

class SessionRepository {
public:
  virtual ~SessionRepository() = default;
  virtual void addStudySession(const StudySessionRecord &record) = 0;
  virtual std::vector<StudySessionRecord> listStudySessions(const std::string &student_id,
                                                            int limit = 100) = 0;
  virtual void addRevision(const RevisionRecord &record) = 0;
  virtual std::vector<RevisionRecord> listRevisions(const std::string &student_id,
                                                    int limit = 100) = 0;
};

class ScheduleRepository {
public:
  virtual ~ScheduleRepository() = default;
  virtual void saveSchedule(const StudySchedule &schedule) = 0;
  virtual std::optional<StudySchedule> getLatestSchedule(const std::string &student_id) = 0;
  virtual std::vector<StudySchedule> listScheduleHistory(const std::string &student_id,
                                                         int limit = 25) = 0;
  virtual bool updateSessionCompletion(const std::string &student_id,
                                       int version,
                                       const std::string &session_id,
                                       bool completed) = 0;
};

struct ModelMetadataRecord {
  std::string model_version;
  std::string dataset_version;
  std::string checkpoint_path;
  int64_t input_dim = 16;
  double val_rmse = 0.0;
  double test_rmse = 0.0;
  std::string recorded_at;
};

class ModelMetadataRepository {
public:
  virtual ~ModelMetadataRepository() = default;
  virtual void upsertModelMetadata(const ModelMetadataRecord &meta) = 0;
  virtual std::optional<ModelMetadataRecord> getLatestModelMetadata() = 0;
};

// ============================================================================
// SQLite Concrete Implementation
// ============================================================================

class SqlitePersistenceStore : public StudentRepository,
                               public KnowledgeStateRepository,
                               public AssessmentRepository,
                               public SessionRepository,
                               public ScheduleRepository,
                               public ModelMetadataRepository {
public:
  static constexpr int kCurrentSchemaVersion = 1;

  explicit SqlitePersistenceStore(const std::string &db_path);
  ~SqlitePersistenceStore() override;

  SqlitePersistenceStore(const SqlitePersistenceStore &) = delete;
  SqlitePersistenceStore &operator=(const SqlitePersistenceStore &) = delete;

  int getSchemaVersion();
  bool isHealthy();

  // StudentRepository
  void upsertStudent(const StudentProfile &profile) override;
  std::optional<StudentProfile> getStudent(const std::string &student_id) override;
  std::vector<StudentProfile> listStudents() override;

  // KnowledgeStateRepository
  void upsertState(const ConceptKnowledgeState &state) override;
  std::optional<ConceptKnowledgeState> getState(const std::string &student_id,
                                                const std::string &concept_id) override;
  std::unordered_map<std::string, ConceptKnowledgeState>
  getAllStates(const std::string &student_id) override;

  // AssessmentRepository
  void addAssessment(const AssessmentRecord &record) override;
  std::vector<AssessmentRecord> listAssessments(const std::string &student_id,
                                                int limit = 100) override;

  // SessionRepository
  void addStudySession(const StudySessionRecord &record) override;
  std::vector<StudySessionRecord> listStudySessions(const std::string &student_id,
                                                    int limit = 100) override;
  void addRevision(const RevisionRecord &record) override;
  std::vector<RevisionRecord> listRevisions(const std::string &student_id,
                                            int limit = 100) override;

  // ScheduleRepository
  void saveSchedule(const StudySchedule &schedule) override;
  std::optional<StudySchedule> getLatestSchedule(const std::string &student_id) override;
  std::vector<StudySchedule> listScheduleHistory(const std::string &student_id,
                                                 int limit = 25) override;
  bool updateSessionCompletion(const std::string &student_id,
                               int version,
                               const std::string &session_id,
                               bool completed) override;

  // ModelMetadataRepository
  void upsertModelMetadata(const ModelMetadataRecord &meta) override;
  std::optional<ModelMetadataRecord> getLatestModelMetadata() override;

private:
  void runMigrations();
  void execSql(const std::string &sql);

  sqlite3 *db_ = nullptr;
  std::mutex mutex_;
};

} // namespace studify::persistence

#endif // STUDIFY_PERSISTENCE_HPP
