#include "syllabus_loader.hpp"
#include <algorithm>
#include <fstream>
#include <nlohmann/json.hpp>
#include <queue>
#include <set>
#include <sstream>
#include <unordered_set>

namespace studify {

namespace fs = std::filesystem;

namespace {

std::optional<double> extractJsonOptDouble(const nlohmann::json &obj,
                                           const char *key) {
  if (!obj.contains(key) || obj[key].is_null()) {
    return std::nullopt;
  }
  if (obj[key].is_number()) {
    return obj[key].get<double>();
  }
  return std::nullopt;
}

std::optional<double> extractImportance(const nlohmann::json &node,
                                        std::optional<double> parent_total_marks) {
  if (node.contains("importance") && node["importance"].is_object()) {
    const auto &imp = node["importance"];
    if (imp.contains("exam_weightage") && imp["exam_weightage"].is_object()) {
      const auto &ew = imp["exam_weightage"];
      if (ew.contains("normalized_weight") && ew["normalized_weight"].is_number()) {
        return std::clamp(ew["normalized_weight"].get<double>(), 0.05, 1.0);
      }
      if (ew.contains("marks") && ew["marks"].is_number() &&
          parent_total_marks.has_value() && *parent_total_marks > 0.0) {
        return std::clamp(ew["marks"].get<double>() / *parent_total_marks,
                          0.05, 1.0);
      }
    }
  }
  // CBSE unit_group_weightage extension
  if (node.contains("extensions") && node["extensions"].is_object()) {
    const auto &ext = node["extensions"];
    if (ext.contains("unit_group_weightage") &&
        ext["unit_group_weightage"].is_object()) {
      const auto &ug = ext["unit_group_weightage"];
      if (ug.contains("combined_marks") && ug["combined_marks"].is_number() &&
          parent_total_marks.has_value() && *parent_total_marks > 0.0) {
        size_t group_sz =
            (ug.contains("units") && ug["units"].is_array() && !ug["units"].empty())
                ? ug["units"].size()
                : 1;
        double est = ug["combined_marks"].get<double>() /
                     (static_cast<double>(group_sz) * (*parent_total_marks));
        return std::clamp(est, 0.05, 1.0);
      }
    }
  }
  return std::nullopt;
}

SyllabusDef parseCanonicalSyllabusFile(const fs::path &path) {
  std::ifstream in(path);
  if (!in.is_open()) {
    throw std::runtime_error("Cannot open syllabus JSON: " + path.string());
  }
  nlohmann::json j = nlohmann::json::parse(in);

  SyllabusDef syl;
  const auto &meta = j.at("metadata");
  syl.id = meta.at("syllabus_id").get<std::string>();
  syl.board = meta.at("board").get<std::string>();
  syl.grade_class = meta.at("class").get<int>();
  syl.academic_year = meta.value("academic_year", "2026-27");
  syl.curriculum_status = meta.value("curriculum_status", "");

  std::string primary_sub =
      j.at("subjects").at(0).value("name", syl.id);
  syl.name = syl.board + " Class " + std::to_string(syl.grade_class) + " - " +
             primary_sub;

  std::optional<double> root_theory_marks =
      extractJsonOptDouble(meta, "theory_marks");
  if (!root_theory_marks.has_value()) {
    root_theory_marks = extractJsonOptDouble(meta, "total_marks");
  }

  for (const auto &sj : j.at("subjects")) {
    SubjectDef sub;
    sub.id = sj.at("id").get<std::string>();
    sub.name = sj.at("name").get<std::string>();
    sub.canonical_subject = sj.value("canonical_subject", sub.name);
    if (sj.contains("subject_code") && sj["subject_code"].is_string()) {
      sub.subject_code = sj["subject_code"].get<std::string>();
    }
    sub.total_marks = extractJsonOptDouble(sj, "theory_marks");
    if (!sub.total_marks.has_value()) {
      sub.total_marks = extractJsonOptDouble(sj, "total_marks");
    }
    if (!sub.total_marks.has_value()) {
      sub.total_marks = root_theory_marks;
    }

    const size_t n_ch = sj.at("chapters").size();
    const double uniform_fallback =
        (n_ch > 0) ? std::clamp(1.0 / static_cast<double>(n_ch), 0.1, 0.9) : 0.5;

    for (const auto &cj : sj.at("chapters")) {
      ChapterDef ch;
      ch.id = cj.at("id").get<std::string>();
      ch.name = cj.at("name").get<std::string>();
      if (cj.contains("chapter_number") && cj["chapter_number"].is_string()) {
        ch.chapter_number = cj["chapter_number"].get<std::string>();
      }
      ch.component_type = cj.value("component_type", "theory");
      ch.verified_importance = extractImportance(cj, sub.total_marks);
      ch.derived_importance =
          ch.verified_importance.value_or(std::clamp(uniform_fallback * 2.5, 0.25, 0.85));

      for (const auto &tj : cj.at("topics")) {
        TopicDef tp;
        tp.id = tj.at("id").get<std::string>();
        tp.name = tj.at("name").get<std::string>();
        tp.component_type = tj.value("component_type", ch.component_type);

        for (const auto &coj : tj.at("concepts")) {
          ConceptDef co;
          co.id = coj.at("id").get<std::string>();
          co.name = coj.at("name").get<std::string>();
          co.component_type = coj.value("component_type", tp.component_type);
          if (coj.contains("prerequisites") && coj["prerequisites"].is_array()) {
            for (const auto &pr : coj["prerequisites"]) {
              if (pr.is_string()) {
                co.prerequisites.push_back(pr.get<std::string>());
              }
            }
          }
          if (coj.contains("learning_objectives") &&
              coj["learning_objectives"].is_array()) {
            for (const auto &lo : coj["learning_objectives"]) {
              if (lo.is_string()) {
                co.learning_objectives.push_back(lo.get<std::string>());
              }
            }
          }
          co.verified_importance = extractImportance(coj, sub.total_marks);
          // Do not fabricate concept-level marks by dividing chapter marks;
          // inherit chapter importance strictly as a bounded contextual prior when verified at chapter level
          co.effective_importance =
              co.verified_importance.value_or(ch.derived_importance);
          tp.concepts.push_back(std::move(co));
        }
        ch.topics.push_back(std::move(tp));
      }
      sub.chapters.push_back(std::move(ch));
    }
    syl.subjects.push_back(std::move(sub));
  }
  return syl;
}

ConceptDef makeStaticConcept(const std::string &id, const std::string &name,
                             const std::vector<std::string> &prereqs,
                             double importance,
                             const std::string &comp = "theory") {
  ConceptDef c;
  c.id = id;
  c.name = name;
  c.component_type = comp;
  c.prerequisites = prereqs;
  c.verified_importance = importance;
  c.effective_importance = importance;
  return c;
}

} // namespace

fs::path resolveSyllabusRoot() {
  const std::vector<fs::path> candidates = {
      "/app/syllabus",
      "syllabus",
      "../syllabus",
      "../../syllabus",
  };
  for (const auto &p : candidates) {
    if (fs::exists(p) && fs::is_directory(p)) {
      return fs::weakly_canonical(p);
    }
  }
  return {};
}

bool SyllabusRegistry::validateDAG(const SyllabusDef &syllabus,
                                   std::vector<std::string> *topo_order,
                                   std::string *out_error) {
  std::unordered_map<std::string, std::vector<std::string>> adj;
  std::unordered_map<std::string, int> indegree;
  std::vector<std::string> all_ids;

  for (const auto &sub : syllabus.subjects) {
    for (const auto &ch : sub.chapters) {
      for (const auto &tp : ch.topics) {
        for (const auto &co : tp.concepts) {
          if (indegree.count(co.id) > 0) {
            if (out_error)
              *out_error = "Duplicate concept ID: " + co.id;
            return false;
          }
          indegree[co.id] = 0;
          adj[co.id] = {};
          all_ids.push_back(co.id);
        }
      }
    }
  }

  for (const auto &sub : syllabus.subjects) {
    for (const auto &ch : sub.chapters) {
      for (const auto &tp : ch.topics) {
        for (const auto &co : tp.concepts) {
          for (const auto &pre : co.prerequisites) {
            if (indegree.count(pre) == 0) {
              // Ignore cross-syllabus external prerequisite references safely if missing,
              // or record warning; keep DAG strictly valid on internal nodes
              continue;
            }
            if (pre == co.id) {
              if (out_error)
                *out_error = "Self-loop prerequisite on concept: " + co.id;
              return false;
            }
            adj[pre].push_back(co.id);
            ++indegree[co.id];
          }
        }
      }
    }
  }

  // Kahn's topological sort preserving original deterministic order via queue
  std::queue<std::string> q;
  for (const auto &id : all_ids) {
    if (indegree[id] == 0) {
      q.push(id);
    }
  }

  std::vector<std::string> order;
  order.reserve(all_ids.size());
  while (!q.empty()) {
    std::string cur = std::move(q.front());
    q.pop();
    order.push_back(cur);
    for (const auto &nxt : adj[cur]) {
      if (--indegree[nxt] == 0) {
        q.push(nxt);
      }
    }
  }

  if (order.size() != all_ids.size()) {
    if (out_error)
      *out_error = "Cycle detected in concept prerequisite DAG.";
    return false;
  }

  if (topo_order) {
    *topo_order = std::move(order);
  }
  return true;
}

bool SyllabusRegistry::registerSyllabus(SyllabusDef syllabus,
                                        std::string *out_error) {
  if (syllabus.id.empty() || syllabus.subjects.empty()) {
    if (out_error)
      *out_error = "Syllabus must have non-empty id and at least one subject.";
    return false;
  }
  if (!validateDAG(syllabus, nullptr, out_error)) {
    return false;
  }
  const std::string id = syllabus.id;
  if (syllabi_.count(id) == 0) {
    ordered_ids_.push_back(id);
  }
  syllabi_[id] = std::move(syllabus);
  return true;
}

SyllabusDef SyllabusRegistry::filterSyllabusSubjects(
    const SyllabusDef &source,
    const std::vector<std::string> &subject_filters) {
  if (subject_filters.empty()) {
    return source;
  }
  auto lower = [](std::string s) {
    for (char &c : s) {
      c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
    }
    return s;
  };

  std::vector<std::string> needles;
  needles.reserve(subject_filters.size());
  for (const auto &f : subject_filters) {
    if (!f.empty()) {
      needles.push_back(lower(f));
    }
  }
  if (needles.empty()) {
    return source;
  }

  SyllabusDef out = source;
  out.subjects.clear();
  for (const auto &sub : source.subjects) {
    std::string sid = lower(sub.id);
    std::string sname = lower(sub.name);
    std::string scanon = lower(sub.canonical_subject);
    bool match = false;
    for (const auto &n : needles) {
      if (sid == n || sname == n || scanon == n ||
          sname.find(n) != std::string::npos ||
          scanon.find(n) != std::string::npos) {
        match = true;
        break;
      }
    }
    if (match) {
      out.subjects.push_back(sub);
    }
  }
  if (out.subjects.empty()) {
    return source;
  }
  return out;
}

void SyllabusRegistry::loadFromDirectory(const fs::path &syllabus_root) {
  syllabi_.clear();
  ordered_ids_.clear();

  if (!syllabus_root.empty() && fs::exists(syllabus_root)) {
    std::vector<fs::path> json_files;
    for (const auto &board : {"CBSE", "CISCE"}) {
      fs::path bdir = syllabus_root / board;
      if (!fs::exists(bdir))
        continue;
      for (const auto &entry : fs::recursive_directory_iterator(bdir)) {
        if (entry.is_regular_file() && entry.path().extension() == ".json") {
          json_files.push_back(entry.path());
        }
      }
    }
    std::sort(json_files.begin(), json_files.end());

    for (const auto &jf : json_files) {
      try {
        SyllabusDef s = parseCanonicalSyllabusFile(jf);
        registerSyllabus(std::move(s));
      } catch (...) {
        // Skip invalid JSON gracefully without crashing startup
      }
    }
  }

  buildCompositeTracks();
}

void SyllabusRegistry::buildCompositeTracks() {
  auto mergeCBSEClass = [&](const std::string &track_id,
                            const std::string &track_name,
                            int grade,
                            const std::vector<std::string> &sub_ids) {
    SyllabusDef track;
    track.id = track_id;
    track.name = track_name;
    track.board = "CBSE";
    track.grade_class = grade;
    track.academic_year = "2026-27";
    track.curriculum_status = "officially_published_syllabus";

    for (const auto &sid : sub_ids) {
      auto it = syllabi_.find(sid);
      if (it != syllabi_.end()) {
        for (const auto &sub : it->second.subjects) {
          track.subjects.push_back(sub);
        }
      }
    }
    if (!track.subjects.empty()) {
      registerSyllabus(std::move(track));
    }
  };

  mergeCBSEClass("class-10", "CBSE Class 10 Complete", 10,
                 {"cbse-class10-science-2026-27",
                  "cbse-class10-mathematics-2026-27",
                  "cbse-class10-english-2026-27",
                  "cbse-class10-social-science-2026-27"});
  mergeCBSEClass("class-11", "CBSE Class 11 Science", 11,
                 {"cbse-class11-physics-2026-27",
                  "cbse-class11-chemistry-2026-27",
                  "cbse-class11-mathematics-2026-27",
                  "cbse-class11-computer-science-2026-27",
                  "cbse-class11-english-2026-27"});
  mergeCBSEClass("class-12", "CBSE Class 12 Science", 12,
                 {"cbse-class12-physics-2026-27",
                  "cbse-class12-chemistry-2026-27",
                  "cbse-class12-mathematics-2026-27",
                  "cbse-class12-computer-science-2026-27",
                  "cbse-class12-english-2026-27"});

  // JEE track: combines canonical CBSE Class 11 & 12 Physics, Chemistry, Mathematics when present,
  // or falls back to clean static concept hierarchy
  {
    SyllabusDef jee;
    jee.id = "jee";
    jee.name = "JEE (Main & Advanced)";
    jee.board = "NTA / CBSE NCERT";
    jee.grade_class = 12;
    jee.academic_year = "2026-27";
    jee.curriculum_status = "officially_published_syllabus";

    auto appendSubjectFrom = [&](const std::string &src_id,
                                 const std::string &label_suffix) {
      auto it = syllabi_.find(src_id);
      if (it == syllabi_.end())
        return;
      for (auto sub : it->second.subjects) {
        sub.name = sub.name + " (" + label_suffix + ")";
        jee.subjects.push_back(std::move(sub));
      }
    };
    appendSubjectFrom("cbse-class11-physics-2026-27", "Class XI");
    appendSubjectFrom("cbse-class12-physics-2026-27", "Class XII");
    appendSubjectFrom("cbse-class11-chemistry-2026-27", "Class XI");
    appendSubjectFrom("cbse-class12-chemistry-2026-27", "Class XII");
    appendSubjectFrom("cbse-class11-mathematics-2026-27", "Class XI");
    appendSubjectFrom("cbse-class12-mathematics-2026-27", "Class XII");

    if (jee.subjects.empty()) {
      SubjectDef phy{"jee-physics", "Physics", "Physics", "PHY", 100.0, {}};
      ChapterDef kin{"phy-kinematics", "Kinematics & Vectors", "Unit 1", "theory", 6.0, 0.70, 0.70, {}};
      kin.topics.push_back({"phy-kin-t1", "Vectors & Motion", "theory", {
          makeStaticConcept("phy-kin-vectors", "Vectors & Resolution", {}, 0.70),
          makeStaticConcept("phy-kin-1d", "1D Motion & Calculus", {"phy-kin-vectors"}, 0.65),
          makeStaticConcept("phy-kin-proj", "Projectile & Relative Motion", {"phy-kin-1d"}, 0.72),
      }});
      ChapterDef nlm{"phy-nlm", "Laws of Motion & Rotational Dynamics", "Unit 2", "theory", 10.0, 0.85, 0.85, {}};
      nlm.topics.push_back({"phy-nlm-t1", "Dynamics & Torque", "theory", {
          makeStaticConcept("phy-nlm-fbd", "Newton's Laws & Free Body Diagrams", {"phy-kin-vectors"}, 0.80),
          makeStaticConcept("phy-wpe-thm", "Work-Energy Theorem", {"phy-nlm-fbd"}, 0.75),
          makeStaticConcept("phy-rot-torque", "Torque & Rotational Dynamics", {"phy-wpe-thm", "phy-nlm-fbd"}, 0.90),
      }});
      phy.chapters.push_back(std::move(kin));
      phy.chapters.push_back(std::move(nlm));
      jee.subjects.push_back(std::move(phy));
    }
    registerSyllabus(std::move(jee));
  }

  // NEET track: Physics + Chemistry from CBSE 11/12 + Biology canonical concepts
  {
    SyllabusDef neet;
    neet.id = "neet";
    neet.name = "NEET (UG Medical)";
    neet.board = "NTA / NCERT";
    neet.grade_class = 12;
    neet.academic_year = "2026-27";
    neet.curriculum_status = "officially_published_syllabus";

    SubjectDef bio{"neet-biology", "Biology (Botany & Zoology)", "Biology", "BIO", 360.0, {}};
    ChapterDef cell{"bio-cell", "Cell Structure & Biomolecules", "Unit 3", "theory", 40.0, 0.80, 0.80, {}};
    cell.topics.push_back({"bio-cell-t1", "Cell Biology", "theory", {
        makeStaticConcept("bio-cell-organelles", "Prokaryotic vs Eukaryotic Organelles", {}, 0.75),
        makeStaticConcept("bio-cell-division", "Mitosis & Meiosis Cell Cycle", {"bio-cell-organelles"}, 0.82),
    }});
    ChapterDef gen{"bio-genetics", "Genetics & Evolution", "Unit 7", "theory", 70.0, 0.95, 0.95, {}};
    gen.topics.push_back({"bio-gen-t1", "Molecular Inheritance", "theory", {
        makeStaticConcept("bio-gen-mendel", "Mendelian Laws & Deviations", {"bio-cell-division"}, 0.88),
        makeStaticConcept("bio-gen-dna", "DNA Replication, Transcription & Translation", {"bio-gen-mendel"}, 0.95),
        makeStaticConcept("bio-gen-lac", "Lac Operon & Gene Regulation", {"bio-gen-dna"}, 0.85),
    }});
    ChapterDef phys{"bio-human-phys", "Human Physiology", "Unit 5", "theory", 72.0, 0.90, 0.90, {}};
    phys.topics.push_back({"bio-phys-t1", "Systemic Physiology", "theory", {
        makeStaticConcept("bio-phys-resp", "Breathing & Exchange of Gases", {"bio-cell-organelles"}, 0.82),
        makeStaticConcept("bio-phys-circ", "Body Fluids & Double Circulation", {"bio-phys-resp"}, 0.88),
        makeStaticConcept("bio-phys-neural", "Neural Control & Endocrine Coordination", {"bio-phys-circ"}, 0.90),
    }});
    bio.chapters = {std::move(cell), std::move(gen), std::move(phys)};
    neet.subjects.push_back(std::move(bio));

    for (const auto &sid : {"cbse-class11-physics-2026-27",
                            "cbse-class12-physics-2026-27",
                            "cbse-class11-chemistry-2026-27",
                            "cbse-class12-chemistry-2026-27"}) {
      auto it = syllabi_.find(sid);
      if (it != syllabi_.end()) {
        for (auto sub : it->second.subjects) {
          sub.name = sub.name + " (Class " + std::to_string(it->second.grade_class) + ")";
          neet.subjects.push_back(std::move(sub));
        }
      }
    }
    registerSyllabus(std::move(neet));
  }

  // NDA track: Mathematics + Physics + Chemistry + English
  {
    SyllabusDef nda;
    nda.id = "nda";
    nda.name = "NDA & NA (Defence Services)";
    nda.board = "UPSC";
    nda.grade_class = 12;
    nda.academic_year = "2026-27";
    nda.curriculum_status = "officially_published_syllabus";

    for (const auto &sid : {"cbse-class11-mathematics-2026-27",
                            "cbse-class12-mathematics-2026-27",
                            "cbse-class11-physics-2026-27",
                            "cbse-class10-science-2026-27",
                            "cbse-class12-english-2026-27"}) {
      auto it = syllabi_.find(sid);
      if (it != syllabi_.end()) {
        for (auto sub : it->second.subjects) {
          sub.name = sub.name + " (Class " + std::to_string(it->second.grade_class) + ")";
          nda.subjects.push_back(std::move(sub));
        }
      }
    }
    if (!nda.subjects.empty()) {
      registerSyllabus(std::move(nda));
    }
  }
}

bool SyllabusRegistry::hasSyllabus(const std::string &syllabus_id) const {
  return syllabi_.count(syllabus_id) > 0;
}

const SyllabusDef *
SyllabusRegistry::getSyllabus(const std::string &syllabus_id) const {
  auto it = syllabi_.find(syllabus_id);
  if (it == syllabi_.end()) {
    return nullptr;
  }
  return &it->second;
}

std::vector<SyllabusSummary> SyllabusRegistry::listSummaries() const {
  std::vector<SyllabusSummary> out;
  out.reserve(ordered_ids_.size());
  for (const auto &id : ordered_ids_) {
    const auto &s = syllabi_.at(id);
    SyllabusSummary sum;
    sum.id = s.id;
    sum.name = s.name;
    sum.board = s.board;
    sum.grade_class = s.grade_class;
    sum.academic_year = s.academic_year;
    sum.subject_count = s.subjects.size();
    for (const auto &sub : s.subjects) {
      sum.chapter_count += sub.chapters.size();
      for (const auto &ch : sub.chapters) {
        sum.topic_count += ch.topics.size();
        for (const auto &tp : ch.topics) {
          sum.concept_count += tp.concepts.size();
        }
      }
    }
    sum.dag_valid = validateDAG(s);
    out.push_back(std::move(sum));
  }
  return out;
}

std::vector<ConceptRef>
SyllabusRegistry::getConceptsTopological(const std::string &syllabus_id) const {
  std::vector<ConceptRef> out;
  const SyllabusDef *syl = getSyllabus(syllabus_id);
  if (!syl) {
    return out;
  }

  std::unordered_map<std::string, ConceptRef> lookup;
  for (const auto &sub : syl->subjects) {
    for (const auto &ch : sub.chapters) {
      for (const auto &tp : ch.topics) {
        for (const auto &co : tp.concepts) {
          ConceptRef ref;
          ref.syllabus_id = syl->id;
          ref.subject_id = sub.id;
          ref.subject_name = sub.name;
          ref.chapter_id = ch.id;
          ref.chapter_name = ch.name;
          ref.topic_id = tp.id;
          ref.topic_name = tp.name;
          ref.concept_def = &co;
          lookup[co.id] = std::move(ref);
        }
      }
    }
  }

  std::vector<std::string> order;
  if (validateDAG(*syl, &order)) {
    out.reserve(order.size());
    for (const auto &cid : order) {
      auto it = lookup.find(cid);
      if (it != lookup.end()) {
        out.push_back(it->second);
      }
    }
  }
  return out;
}

std::optional<ConceptRef>
SyllabusRegistry::findConcept(const std::string &syllabus_id,
                              const std::string &concept_id) const {
  const SyllabusDef *syl = getSyllabus(syllabus_id);
  if (!syl) {
    return std::nullopt;
  }
  for (const auto &sub : syl->subjects) {
    for (const auto &ch : sub.chapters) {
      for (const auto &tp : ch.topics) {
        for (const auto &co : tp.concepts) {
          if (co.id == concept_id) {
            ConceptRef ref;
            ref.syllabus_id = syl->id;
            ref.subject_id = sub.id;
            ref.subject_name = sub.name;
            ref.chapter_id = ch.id;
            ref.chapter_name = ch.name;
            ref.topic_id = tp.id;
            ref.topic_name = tp.name;
            ref.concept_def = &co;
            return ref;
          }
        }
      }
    }
  }
  return std::nullopt;
}

} // namespace studify
