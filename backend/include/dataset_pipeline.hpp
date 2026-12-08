#ifndef DATASET_PIPELINE_HPP
#define DATASET_PIPELINE_HPP

#include "answer_grader_ann.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <nlohmann/json.hpp>
#include <numeric>
#include <random>
#include <sstream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace grader::dataset {

namespace fs = std::filesystem;

struct RawRecord {
  std::string source_file;
  std::string record_id;
  std::string question_group;
  std::string question_text;
  std::string reference_answer;
  std::string student_answer;
  float raw_score = 0.0f;
  float max_scale = 5.0f;
  bool is_binary = false;
};

struct PreparedSample {
  std::string record_id;
  std::string question_group;
  std::string reference_answer;
  std::string student_answer;
  std::vector<float> features;
  float target_score = 0.0f; // normalized [0, 1]
};

struct DatasetReport {
  std::string dataset_root;
  std::vector<std::string> files_loaded;
  std::vector<std::pair<std::string, std::string>> files_skipped;
  size_t total_rows_scanned = 0;
  size_t valid_raw_rows = 0;
  size_t missing_or_empty_rows = 0;
  size_t malformed_rows = 0;
  size_t duplicate_pairs_merged = 0;
  size_t conflicting_label_groups = 0;
  size_t unique_samples = 0;
  size_t unique_question_groups = 0;

  size_t train_size = 0;
  size_t val_size = 0;
  size_t test_size = 0;
  size_t train_groups = 0;
  size_t val_groups = 0;
  size_t test_groups = 0;
  bool leakage_check_passed = false;

  float target_min = 0.0f;
  float target_max = 0.0f;
  float target_mean = 0.0f;
  float target_std = 0.0f;
  std::array<size_t, 5> score_bins{}; // [0-0.2), [0.2-0.4), [0.4-0.6), [0.6-0.8), [0.8-1.0]
  size_t positive_count_ge_0_6 = 0;
  size_t negative_count_lt_0_6 = 0;

  nlohmann::json toJson() const {
    nlohmann::json skipped = nlohmann::json::array();
    for (const auto &p : files_skipped) {
      skipped.push_back({{"file", p.first}, {"reason", p.second}});
    }
    return {
        {"dataset_root", dataset_root},
        {"files_loaded", files_loaded},
        {"files_skipped", skipped},
        {"total_rows_scanned", total_rows_scanned},
        {"valid_raw_rows", valid_raw_rows},
        {"missing_or_empty_rows", missing_or_empty_rows},
        {"malformed_rows", malformed_rows},
        {"duplicate_pairs_merged", duplicate_pairs_merged},
        {"conflicting_label_groups", conflicting_label_groups},
        {"unique_samples", unique_samples},
        {"unique_question_groups", unique_question_groups},
        {"splits",
         {{"train_samples", train_size},
          {"val_samples", val_size},
          {"test_samples", test_size},
          {"train_groups", train_groups},
          {"val_groups", val_groups},
          {"test_groups", test_groups},
          {"leakage_check_passed", leakage_check_passed}}},
        {"target_distribution",
         {{"min", target_min},
          {"max", target_max},
          {"mean", target_mean},
          {"std", target_std},
          {"bins_0_20_40_60_80_100", score_bins},
          {"positive_ge_0_60", positive_count_ge_0_6},
          {"negative_lt_0_60", negative_count_lt_0_6}}},
    };
  }
};

struct DatasetSplits {
  std::vector<PreparedSample> train;
  std::vector<PreparedSample> val;
  std::vector<PreparedSample> test;
  DatasetReport report;
};

struct EvaluationMetrics {
  size_t count = 0;
  double mae = 0.0;
  double rmse = 0.0;
  double mse = 0.0;
  double pearson_r = 0.0;
  double spearman_rho = 0.0;

  // Thresholded classification metrics at threshold >= 0.60 (equivalent to >= 3.0 / 5.0)
  double threshold = 0.60;
  size_t tp = 0, fp = 0, tn = 0, fn = 0;
  double accuracy = 0.0;
  double precision = 0.0;
  double recall = 0.0;
  double f1 = 0.0;
  double roc_auc = 0.0;

  double pred_min = 0.0;
  double pred_max = 0.0;
  double pred_mean = 0.0;
  double target_mean = 0.0;
  size_t non_finite_predictions = 0;

  nlohmann::json toJson() const {
    return {
        {"count", count},
        {"mae_0_1", mae},
        {"mae_0_5", mae * 5.0},
        {"rmse_0_1", rmse},
        {"rmse_0_5", rmse * 5.0},
        {"mse_0_1", mse},
        {"pearson_r", pearson_r},
        {"spearman_rho", spearman_rho},
        {"threshold", threshold},
        {"confusion_matrix", {{"tp", tp}, {"fp", fp}, {"tn", tn}, {"fn", fn}}},
        {"accuracy", accuracy},
        {"precision", precision},
        {"recall", recall},
        {"f1", f1},
        {"roc_auc", roc_auc},
        {"prediction_range",
         {{"min", pred_min},
          {"max", pred_max},
          {"mean", pred_mean},
          {"target_mean", target_mean},
          {"non_finite", non_finite_predictions}}},
    };
  }
};

namespace detail {

inline std::string toLowerTrim(const std::string &s) {
  size_t start = 0;
  while (start < s.size() &&
         std::isspace(static_cast<unsigned char>(s[start]))) {
    ++start;
  }
  size_t end = s.size();
  while (end > start &&
         std::isspace(static_cast<unsigned char>(s[end - 1]))) {
    --end;
  }
  std::string out = s.substr(start, end - start);
  for (char &c : out) {
    c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
  }
  return out;
}

// RFC-4180 CSV record reader supporting quoted fields & embedded newlines
inline bool readCSVRecord(std::istream &in, std::vector<std::string> &cols) {
  cols.clear();
  std::string field;
  bool in_quotes = false;
  bool saw_any = false;
  char c = '\0';

  while (in.get(c)) {
    saw_any = true;
    if (in_quotes) {
      if (c == '"') {
        if (in.peek() == '"') {
          in.get(c);
          field.push_back('"');
        } else {
          in_quotes = false;
        }
      } else {
        field.push_back(c);
      }
    } else {
      if (c == '"') {
        in_quotes = true;
      } else if (c == ',') {
        cols.push_back(std::move(field));
        field.clear();
      } else if (c == '\r') {
        if (in.peek() == '\n') {
          in.get(c);
        }
        cols.push_back(std::move(field));
        return true;
      } else if (c == '\n') {
        cols.push_back(std::move(field));
        return true;
      } else {
        field.push_back(c);
      }
    }
  }

  if (saw_any) {
    cols.push_back(std::move(field));
    return true;
  }
  return false;
}

inline std::string canonicalPairKey(const std::string &ref_ans,
                                    const std::string &stu_ans) {
  auto joinTokens = [](const std::vector<std::string> &toks) {
    std::string out;
    for (size_t i = 0; i < toks.size(); ++i) {
      if (i > 0) {
        out.push_back(' ');
      }
      out += toks[i];
    }
    return out;
  };
  return joinTokens(tokenizeNormalized(ref_ans)) + "\t||\t" +
         joinTokens(tokenizeNormalized(stu_ans));
}

inline std::string extractQuestionGroup(const std::string &id,
                                        const std::string &question) {
  // Mohler IDs look like E01.Q01.A00 -> group by E01.Q01
  if (!id.empty()) {
    auto dot1 = id.find('.');
    if (dot1 != std::string::npos) {
      auto dot2 = id.find('.', dot1 + 1);
      if (dot2 != std::string::npos) {
        return id.substr(0, dot2);
      }
    }
  }
  return toLowerTrim(normalizeWhitespace(question));
}

inline std::vector<double> computeRanks(const std::vector<double> &vals) {
  const size_t n = vals.size();
  std::vector<size_t> order(n);
  std::iota(order.begin(), order.end(), 0);
  std::sort(order.begin(), order.end(),
            [&](size_t a, size_t b) { return vals[a] < vals[b]; });
  std::vector<double> ranks(n, 0.0);
  size_t i = 0;
  while (i < n) {
    size_t j = i + 1;
    while (j < n && std::abs(vals[order[j]] - vals[order[i]]) < 1e-12) {
      ++j;
    }
    double avg_rank = 0.5 * (static_cast<double>(i) + static_cast<double>(j - 1)) + 1.0;
    for (size_t k = i; k < j; ++k) {
      ranks[order[k]] = avg_rank;
    }
    i = j;
  }
  return ranks;
}

inline double computePearson(const std::vector<double> &x,
                             const std::vector<double> &y) {
  if (x.size() < 2 || x.size() != y.size()) {
    return 0.0;
  }
  const double n = static_cast<double>(x.size());
  double mx = std::accumulate(x.begin(), x.end(), 0.0) / n;
  double my = std::accumulate(y.begin(), y.end(), 0.0) / n;
  double num = 0.0, dx2 = 0.0, dy2 = 0.0;
  for (size_t i = 0; i < x.size(); ++i) {
    double dx = x[i] - mx;
    double dy = y[i] - my;
    num += dx * dy;
    dx2 += dx * dx;
    dy2 += dy * dy;
  }
  double denom = std::sqrt(dx2 * dy2);
  return (denom > 1e-12) ? (num / denom) : 0.0;
}

} // namespace detail

inline EvaluationMetrics computeMetrics(const std::vector<double> &preds,
                                        const std::vector<double> &targets,
                                        double threshold = 0.60) {
  EvaluationMetrics m;
  m.threshold = threshold;
  if (preds.empty() || preds.size() != targets.size()) {
    return m;
  }

  m.count = preds.size();
  m.pred_min = 1e9;
  m.pred_max = -1e9;
  double abs_sum = 0.0, sq_sum = 0.0, p_sum = 0.0, t_sum = 0.0;

  std::vector<double> finite_preds;
  std::vector<double> finite_targets;
  finite_preds.reserve(preds.size());
  finite_targets.reserve(targets.size());

  for (size_t i = 0; i < preds.size(); ++i) {
    double p = preds[i];
    double t = targets[i];
    if (!std::isfinite(p) || !std::isfinite(t)) {
      ++m.non_finite_predictions;
      continue;
    }
    finite_preds.push_back(p);
    finite_targets.push_back(t);

    m.pred_min = std::min(m.pred_min, p);
    m.pred_max = std::max(m.pred_max, p);
    p_sum += p;
    t_sum += t;
    double err = p - t;
    abs_sum += std::abs(err);
    sq_sum += err * err;

    bool pred_pos = (p >= threshold);
    bool true_pos = (t >= threshold);
    if (pred_pos && true_pos)
      ++m.tp;
    else if (pred_pos && !true_pos)
      ++m.fp;
    else if (!pred_pos && !true_pos)
      ++m.tn;
    else
      ++m.fn;
  }

  if (finite_preds.empty()) {
    m.pred_min = 0.0;
    m.pred_max = 0.0;
    return m;
  }

  const double n = static_cast<double>(finite_preds.size());
  m.mae = abs_sum / n;
  m.mse = sq_sum / n;
  m.rmse = std::sqrt(m.mse);
  m.pred_mean = p_sum / n;
  m.target_mean = t_sum / n;

  m.pearson_r = detail::computePearson(finite_preds, finite_targets);
  auto rp = detail::computeRanks(finite_preds);
  auto rt = detail::computeRanks(finite_targets);
  m.spearman_rho = detail::computePearson(rp, rt);

  m.accuracy = static_cast<double>(m.tp + m.tn) / n;
  m.precision = (m.tp + m.fp > 0)
                    ? static_cast<double>(m.tp) / static_cast<double>(m.tp + m.fp)
                    : 0.0;
  m.recall = (m.tp + m.fn > 0)
                 ? static_cast<double>(m.tp) / static_cast<double>(m.tp + m.fn)
                 : 0.0;
  m.f1 = (m.precision + m.recall > 1e-12)
             ? (2.0 * m.precision * m.recall) / (m.precision + m.recall)
             : 0.0;

  // Exact ROC-AUC via Mann-Whitney U statistic on thresholded labels
  const size_t pos_total = m.tp + m.fn;
  const size_t neg_total = m.fp + m.tn;
  if (pos_total > 0 && neg_total > 0) {
    std::vector<std::pair<double, bool>> ranked;
    ranked.reserve(finite_preds.size());
    for (size_t i = 0; i < finite_preds.size(); ++i) {
      ranked.emplace_back(finite_preds[i], finite_targets[i] >= threshold);
    }
    std::sort(ranked.begin(), ranked.end(),
              [](const auto &a, const auto &b) { return a.first < b.first; });
    double rank_sum_pos = 0.0;
    size_t i = 0;
    while (i < ranked.size()) {
      size_t j = i + 1;
      while (j < ranked.size() &&
             std::abs(ranked[j].first - ranked[i].first) < 1e-12) {
        ++j;
      }
      double avg_r = 0.5 * (static_cast<double>(i) + static_cast<double>(j - 1)) + 1.0;
      for (size_t k = i; k < j; ++k) {
        if (ranked[k].second) {
          rank_sum_pos += avg_r;
        }
      }
      i = j;
    }
    double u = rank_sum_pos -
               (static_cast<double>(pos_total) * (pos_total + 1)) / 2.0;
    m.roc_auc = u / (static_cast<double>(pos_total) * neg_total);
  }

  return m;
}

inline DatasetSplits loadAndPrepareDatasets(const fs::path &target_path,
                                            int64_t feature_version = 2,
                                            uint32_t seed = 42,
                                            bool include_quora = false,
                                            size_t quora_cap = 20000) {
  DatasetSplits result;
  DatasetReport &rep = result.report;
  rep.dataset_root = target_path.string();

  if (target_path.empty() || !fs::exists(target_path)) {
    throw std::runtime_error("Dataset path does not exist: " +
                             target_path.string());
  }

  std::vector<fs::path> candidate_csvs;
  if (fs::is_directory(target_path)) {
    for (const auto &entry : fs::recursive_directory_iterator(target_path)) {
      if (!entry.is_regular_file()) {
        continue;
      }
      if (detail::toLowerTrim(entry.path().extension().string()) == ".csv") {
        candidate_csvs.push_back(entry.path());
      }
    }
    std::sort(candidate_csvs.begin(), candidate_csvs.end());
  } else {
    candidate_csvs.push_back(target_path);
  }

  std::vector<RawRecord> raw_records;

  for (const auto &csv_path : candidate_csvs) {
    const std::string fname = detail::toLowerTrim(csv_path.filename().string());
    const std::string full = csv_path.string();

    // Prevent MohlerASAG triple-duplication: skip cleaned-* and parsed-* and annotations-*
    if (full.find("MohlerASAG") != std::string::npos) {
      if (fname.rfind("cleaned-", 0) == 0 || fname.rfind("parsed-", 0) == 0) {
        rep.files_skipped.emplace_back(
            csv_path.filename().string(),
            "Derived representation of raw MohlerASAG records (skipped to prevent duplicate leakage)");
        continue;
      }
      if (fname.rfind("annotations-", 0) == 0) {
        rep.files_skipped.emplace_back(
            csv_path.filename().string(),
            "Node alignment annotations without answer-pair scores");
        continue;
      }
    }

    if (fname == "questions.csv" && !include_quora &&
        fs::is_directory(target_path)) {
      rep.files_skipped.emplace_back(
          csv_path.filename().string(),
          "Quora Question Pairs paraphrase dataset (excluded from ASAG regression by default; pass --include-quora if desired)");
      continue;
    }

    std::ifstream file(csv_path);
    if (!file.is_open()) {
      rep.files_skipped.emplace_back(csv_path.filename().string(),
                                     "Could not open file");
      continue;
    }

    std::vector<std::string> header;
    if (!detail::readCSVRecord(file, header) || header.empty()) {
      rep.files_skipped.emplace_back(csv_path.filename().string(),
                                     "Empty or unreadable CSV header");
      continue;
    }

    int id_idx = -1, q_idx = -1, ref_idx = -1, stu_idx = -1, score_idx = -1;
    int q1_idx = -1, q2_idx = -1, dup_idx = -1;

    for (size_t i = 0; i < header.size(); ++i) {
      std::string h = detail::toLowerTrim(header[i]);
      if (h == "id")
        id_idx = static_cast<int>(i);
      else if (h == "question" || h == "qid")
        q_idx = static_cast<int>(i);
      else if (h == "instructor_answer" || h == "reference_answer" ||
               h == "ref_answer")
        ref_idx = static_cast<int>(i);
      else if (h == "student_answer" || h == "stu_answer")
        stu_idx = static_cast<int>(i);
      else if (h == "score_avg" || h == "score" || h == "similarity")
        score_idx = static_cast<int>(i);
      else if (h == "question1")
        q1_idx = static_cast<int>(i);
      else if (h == "question2")
        q2_idx = static_cast<int>(i);
      else if (h == "is_duplicate")
        dup_idx = static_cast<int>(i);
    }

    bool is_asag = (ref_idx >= 0 && stu_idx >= 0 && score_idx >= 0);
    bool is_quora = (q1_idx >= 0 && q2_idx >= 0 && dup_idx >= 0);

    if (!is_asag && !is_quora) {
      rep.files_skipped.emplace_back(csv_path.filename().string(),
                                     "Unsupported CSV schema");
      continue;
    }

    rep.files_loaded.push_back(csv_path.string());
    std::vector<std::string> cols;
    size_t quora_taken = 0;

    while (detail::readCSVRecord(file, cols)) {
      if (cols.size() == 1 && cols[0].empty()) {
        continue;
      }
      ++rep.total_rows_scanned;

      if (cols.size() != header.size()) {
        ++rep.malformed_rows;
        continue;
      }

      if (is_asag) {
        std::string ref_ans = stripStopTags(cols[ref_idx]);
        std::string stu_ans = stripStopTags(cols[stu_idx]);
        std::string rid = (id_idx >= 0) ? normalizeWhitespace(cols[id_idx]) : "";
        std::string qtxt = (q_idx >= 0) ? stripStopTags(cols[q_idx]) : "";

        if (ref_ans.empty() || stu_ans.empty() ||
            tokenizeNormalized(ref_ans).empty() ||
            tokenizeNormalized(stu_ans).empty()) {
          ++rep.missing_or_empty_rows;
          continue;
        }

        try {
          float sc = std::stof(detail::toLowerTrim(cols[score_idx]));
          if (!std::isfinite(sc) || sc < 0.0f) {
            ++rep.malformed_rows;
            continue;
          }
          // MohlerASAG score_avg is strictly on [0.0, 5.0]
          float scale = (sc <= 5.0f) ? 5.0f : 10.0f;
          std::string grp = detail::extractQuestionGroup(rid, qtxt);
          if (grp.empty()) {
            grp = detail::toLowerTrim(ref_ans);
          }
          raw_records.push_back({csv_path.filename().string(), rid, grp, qtxt,
                                 ref_ans, stu_ans, sc, scale, false});
          ++rep.valid_raw_rows;
        } catch (...) {
          ++rep.malformed_rows;
        }
      } else if (is_quora) {
        if (quora_cap > 0 && quora_taken >= quora_cap) {
          continue;
        }
        std::string q1 = normalizeWhitespace(cols[q1_idx]);
        std::string q2 = normalizeWhitespace(cols[q2_idx]);
        if (q1.empty() || q2.empty() || tokenizeNormalized(q1).empty() ||
            tokenizeNormalized(q2).empty()) {
          ++rep.missing_or_empty_rows;
          continue;
        }
        std::string lbl = detail::toLowerTrim(cols[dup_idx]);
        if (lbl != "0" && lbl != "1") {
          ++rep.malformed_rows;
          continue;
        }
        float sc = (lbl == "1") ? 1.0f : 0.0f;
        std::string rid = (id_idx >= 0) ? normalizeWhitespace(cols[id_idx]) : "";
        raw_records.push_back({csv_path.filename().string(), "quora-" + rid,
                               "quora-" + rid, q1, q1, q2, sc, 1.0f, true});
        ++rep.valid_raw_rows;
        ++quora_taken;
      }
    }
  }

  if (raw_records.empty()) {
    throw std::runtime_error("No valid dataset records found under: " +
                             target_path.string());
  }

  // Deduplicate by normalized (ref, stu) pair and detect conflicting labels
  struct AggGroup {
    RawRecord representative;
    std::vector<float> scores;
  };
  std::map<std::string, AggGroup> by_pair;
  for (const auto &r : raw_records) {
    float norm_score = std::clamp(r.raw_score / r.max_scale, 0.0f, 1.0f);
    std::string key = detail::canonicalPairKey(r.reference_answer, r.student_answer);
    auto it = by_pair.find(key);
    if (it == by_pair.end()) {
      by_pair.emplace(key, AggGroup{r, {norm_score}});
    } else {
      it->second.scores.push_back(norm_score);
    }
  }

  std::vector<PreparedSample> deduped;
  deduped.reserve(by_pair.size());
  for (const auto &kv : by_pair) {
    const auto &grp = kv.second;
    if (grp.scores.size() > 1) {
      rep.duplicate_pairs_merged += (grp.scores.size() - 1);
      auto [mn, mx] = std::minmax_element(grp.scores.begin(), grp.scores.end());
      if (*mx - *mn > 1e-4f) {
        ++rep.conflicting_label_groups;
      }
    }
    double avg =
        std::accumulate(grp.scores.begin(), grp.scores.end(), 0.0) /
        static_cast<double>(grp.scores.size());
    float target = static_cast<float>(std::clamp(avg, 0.0, 1.0));

    PreparedSample s;
    s.record_id = grp.representative.record_id;
    s.question_group = grp.representative.question_group;
    s.reference_answer = grp.representative.reference_answer;
    s.student_answer = grp.representative.student_answer;
    s.features =
        (feature_version == 1)
            ? extractPairFeaturesV1(s.reference_answer, s.student_answer)
            : extractPairFeatures(s.reference_answer, s.student_answer);
    s.target_score = target;
    deduped.push_back(std::move(s));
  }

  rep.unique_samples = deduped.size();

  // Target distribution stats
  rep.target_min = 1.0f;
  rep.target_max = 0.0f;
  double sum = 0.0, sq_sum = 0.0;
  for (const auto &s : deduped) {
    rep.target_min = std::min(rep.target_min, s.target_score);
    rep.target_max = std::max(rep.target_max, s.target_score);
    sum += s.target_score;
    sq_sum += static_cast<double>(s.target_score) * s.target_score;
    size_t bin = std::min<size_t>(4, static_cast<size_t>(s.target_score * 5.0f));
    ++rep.score_bins[bin];
    if (s.target_score >= 0.6f)
      ++rep.positive_count_ge_0_6;
    else
      ++rep.negative_count_lt_0_6;
  }
  rep.target_mean = static_cast<float>(sum / static_cast<double>(deduped.size()));
  double var =
      std::max(0.0, (sq_sum / static_cast<double>(deduped.size())) -
                        static_cast<double>(rep.target_mean) * rep.target_mean);
  rep.target_std = static_cast<float>(std::sqrt(var));

  // Question-group stratified splitting (70% train / 15% val / 15% test)
  std::map<std::string, std::vector<PreparedSample>> groups_map;
  for (auto &s : deduped) {
    groups_map[s.question_group].push_back(std::move(s));
  }
  rep.unique_question_groups = groups_map.size();

  struct GroupInfo {
    std::string key;
    double mean_target;
    size_t size;
  };
  std::vector<GroupInfo> groups;
  groups.reserve(groups_map.size());
  for (const auto &kv : groups_map) {
    double gsum = 0.0;
    for (const auto &s : kv.second) {
      gsum += s.target_score;
    }
    groups.push_back(
        {kv.first, gsum / static_cast<double>(kv.second.size()), kv.second.size()});
  }

  // Sort by mean target to stratify, then shuffle within local strata with fixed seed
  std::sort(groups.begin(), groups.end(), [](const GroupInfo &a, const GroupInfo &b) {
    if (std::abs(a.mean_target - b.mean_target) > 1e-6) {
      return a.mean_target < b.mean_target;
    }
    return a.key < b.key;
  });

  std::mt19937 rng(seed);
  // Assign strata of size ~7 (5 train, 1 val, 1 test) ~ 71.4% / 14.3% / 14.3%
  std::unordered_set<std::string> train_g, val_g, test_g;
  for (size_t base = 0; base < groups.size(); base += 7) {
    size_t end = std::min(groups.size(), base + 7);
    std::vector<size_t> local(end - base);
    std::iota(local.begin(), local.end(), base);
    std::shuffle(local.begin(), local.end(), rng);
    for (size_t offset = 0; offset < local.size(); ++offset) {
      const std::string &gk = groups[local[offset]].key;
      if (offset == 0 && local.size() >= 3) {
        test_g.insert(gk);
      } else if (offset == 1 && local.size() >= 2) {
        val_g.insert(gk);
      } else {
        train_g.insert(gk);
      }
    }
  }

  // Guarantee non-empty val and test if >= 3 groups exist
  if (groups.size() >= 3 && (val_g.empty() || test_g.empty())) {
    train_g.clear();
    val_g.clear();
    test_g.clear();
    for (size_t i = 0; i < groups.size(); ++i) {
      if (i % 7 == 0)
        test_g.insert(groups[i].key);
      else if (i % 7 == 1)
        val_g.insert(groups[i].key);
      else
        train_g.insert(groups[i].key);
    }
  }

  for (auto &kv : groups_map) {
    if (test_g.count(kv.first)) {
      for (auto &s : kv.second)
        result.test.push_back(std::move(s));
    } else if (val_g.count(kv.first)) {
      for (auto &s : kv.second)
        result.val.push_back(std::move(s));
    } else {
      for (auto &s : kv.second)
        result.train.push_back(std::move(s));
    }
  }

  // Deterministic sample order within each split
  auto sortById = [](std::vector<PreparedSample> &vec) {
    std::sort(vec.begin(), vec.end(),
              [](const PreparedSample &a, const PreparedSample &b) {
                return a.record_id < b.record_id;
              });
  };
  sortById(result.train);
  sortById(result.val);
  sortById(result.test);

  rep.train_size = result.train.size();
  rep.val_size = result.val.size();
  rep.test_size = result.test.size();
  rep.train_groups = train_g.size();
  rep.val_groups = val_g.size();
  rep.test_groups = test_g.size();

  // Verify zero leakage across splits (both question groups and pair keys)
  std::unordered_set<std::string> seen_pairs_train, seen_pairs_val;
  for (const auto &s : result.train) {
    seen_pairs_train.insert(
        detail::canonicalPairKey(s.reference_answer, s.student_answer));
  }
  for (const auto &s : result.val) {
    seen_pairs_val.insert(
        detail::canonicalPairKey(s.reference_answer, s.student_answer));
  }
  bool leak = false;
  for (const auto &g : val_g) {
    if (train_g.count(g) || test_g.count(g))
      leak = true;
  }
  for (const auto &g : test_g) {
    if (train_g.count(g) || val_g.count(g))
      leak = true;
  }
  for (const auto &s : result.val) {
    if (seen_pairs_train.count(
            detail::canonicalPairKey(s.reference_answer, s.student_answer)))
      leak = true;
  }
  for (const auto &s : result.test) {
    auto k = detail::canonicalPairKey(s.reference_answer, s.student_answer);
    if (seen_pairs_train.count(k) || seen_pairs_val.count(k))
      leak = true;
  }
  rep.leakage_check_passed = !leak;

  return result;
}

} // namespace grader::dataset

#endif // DATASET_PIPELINE_HPP
