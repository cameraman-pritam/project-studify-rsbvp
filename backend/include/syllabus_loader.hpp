#ifndef SYLLABUS_LOADER_HPP
#define SYLLABUS_LOADER_HPP

#include "studify_types.hpp"
#include <filesystem>
#include <string>
#include <unordered_map>
#include <vector>

namespace studify {

struct SyllabusSummary {
  std::string id;
  std::string name;
  std::string board;
  int grade_class = 11;
  std::string academic_year;
  size_t subject_count = 0;
  size_t chapter_count = 0;
  size_t topic_count = 0;
  size_t concept_count = 0;
  bool dag_valid = true;
};

class SyllabusRegistry {
public:
  // Scans canonical JSON files under syllabus_root (e.g. ./syllabus) and registers composite tracks
  void loadFromDirectory(const std::filesystem::path &syllabus_root);

  // Registers an in-memory syllabus (e.g. for unit tests) after validating its DAG
  bool registerSyllabus(SyllabusDef syllabus, std::string *out_error = nullptr);

  // Filters an existing syllabus to matching subject IDs/names/canonical names
  static SyllabusDef filterSyllabusSubjects(const SyllabusDef &source,
                                            const std::vector<std::string> &subject_filters);

  bool hasSyllabus(const std::string &syllabus_id) const;
  const SyllabusDef *getSyllabus(const std::string &syllabus_id) const;
  std::vector<SyllabusSummary> listSummaries() const;

  // Returns flattened ConceptRef list in deterministic topological order
  std::vector<ConceptRef> getConceptsTopological(const std::string &syllabus_id) const;
  std::optional<ConceptRef> findConcept(const std::string &syllabus_id,
                                        const std::string &concept_id) const;

  // Validates prerequisite DAG for cycles and dangling references
  static bool validateDAG(const SyllabusDef &syllabus,
                          std::vector<std::string> *topo_order = nullptr,
                          std::string *out_error = nullptr);

private:
  void buildCompositeTracks();
  std::unordered_map<std::string, SyllabusDef> syllabi_;
  std::vector<std::string> ordered_ids_;
};

std::filesystem::path resolveSyllabusRoot();

} // namespace studify

#endif // SYLLABUS_LOADER_HPP
