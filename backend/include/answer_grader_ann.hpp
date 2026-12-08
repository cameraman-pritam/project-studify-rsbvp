#ifndef ANSWER_GRADER_ANN_HPP
#define ANSWER_GRADER_ANN_HPP

#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <torch/torch.h>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace grader {

constexpr int64_t kNumFeaturesV1 = 8;
constexpr int64_t kNumFeatures = 16;
constexpr size_t kMaxInputChars = 16384;
constexpr uint32_t kBinaryMagic = 0x41534147; // "ASAG"
constexpr uint32_t kBinaryVersion = 2;

struct CheckpointHeader {
  uint32_t magic = kBinaryMagic;
  uint32_t version = kBinaryVersion;
  float learning_rate = 0.002f;
  int64_t input_dim = kNumFeatures;
  int64_t hidden_dim = 64;
  uint32_t feature_version = 2;
  uint32_t model_version = 2;
  int32_t epoch = 0;
  float val_loss = 0.0f;
};

struct InferenceResult {
  bool ok = false;
  float similarity = 0.0f;
  std::string error_code;
  std::string error_message;
};

inline std::string normalizeWhitespace(const std::string &text) {
  std::string out;
  out.reserve(text.size());
  bool prev_space = true;
  for (unsigned char ch : text) {
    if (std::isspace(ch)) {
      if (!prev_space) {
        out.push_back(' ');
        prev_space = true;
      }
    } else {
      out.push_back(static_cast<char>(ch));
      prev_space = false;
    }
  }
  if (!out.empty() && out.back() == ' ') {
    out.pop_back();
  }
  return out;
}

inline std::string stripStopTags(const std::string &text) {
  std::string s = text;
  const std::string tag = "<STOP>";
  size_t pos = 0;
  while ((pos = s.find(tag, pos)) != std::string::npos) {
    s.replace(pos, tag.size(), " ");
  }
  return normalizeWhitespace(s);
}

inline std::vector<std::string> tokenizeNormalized(const std::string &text) {
  std::string cleaned;
  cleaned.reserve(text.size());
  for (unsigned char ch : text) {
    if (std::isalnum(ch) || std::isspace(ch)) {
      cleaned.push_back(static_cast<char>(std::tolower(ch)));
    } else {
      cleaned.push_back(' ');
    }
  }

  std::istringstream iss(cleaned);
  std::vector<std::string> tokens;
  std::string word;
  while (iss >> word) {
    tokens.push_back(std::move(word));
  }
  return tokens;
}

namespace detail {

inline std::string lightStem(const std::string &w) {
  if (w.size() <= 3) {
    return w;
  }
  if (w.size() > 5 && w.compare(w.size() - 3, 3, "ing") == 0) {
    return w.substr(0, w.size() - 3);
  }
  if (w.size() > 4 && w.compare(w.size() - 2, 2, "ed") == 0) {
    return w.substr(0, w.size() - 2);
  }
  if (w.size() > 4 && w.compare(w.size() - 2, 2, "es") == 0) {
    return w.substr(0, w.size() - 2);
  }
  if (w.size() > 3 && w.back() == 's' && w[w.size() - 2] != 's') {
    return w.substr(0, w.size() - 1);
  }
  return w;
}

inline bool isNumericToken(const std::string &w) {
  if (w.empty()) {
    return false;
  }
  bool has_digit = false;
  for (unsigned char ch : w) {
    if (std::isdigit(ch)) {
      has_digit = true;
    } else {
      return false;
    }
  }
  return has_digit;
}

inline bool isNegationToken(const std::string &w) {
  return w == "not" || w == "no" || w == "never" || w == "cannot" ||
         w == "cant" || w == "dont" || w == "doesnt" || w == "didnt" ||
         w == "isnt" || w == "arent" || w == "wont" || w == "without" ||
         w == "neither" || w == "nor" || w == "false";
}

inline float computeSetF1(const std::unordered_set<std::string> &a,
                          const std::unordered_set<std::string> &b) {
  if (a.empty() || b.empty()) {
    return 0.0f;
  }
  size_t matches = 0;
  for (const auto &item : b) {
    if (a.count(item) > 0) {
      ++matches;
    }
  }
  if (matches == 0) {
    return 0.0f;
  }
  float p = static_cast<float>(matches) / static_cast<float>(b.size());
  float r = static_cast<float>(matches) / static_cast<float>(a.size());
  return (2.0f * p * r) / (p + r);
}

inline float computeChar3GramCosine(const std::string &a_raw,
                                    const std::string &b_raw) {
  auto buildCounts = [](const std::string &s) {
    std::unordered_map<uint32_t, float> counts;
    std::string norm;
    norm.reserve(s.size());
    for (unsigned char ch : s) {
      if (std::isalnum(ch) || std::isspace(ch)) {
        norm.push_back(static_cast<char>(std::tolower(ch)));
      }
    }
    if (norm.size() < 3) {
      return counts;
    }
    for (size_t i = 0; i + 2 < norm.size(); ++i) {
      uint32_t key = (static_cast<uint32_t>(static_cast<unsigned char>(norm[i])) << 16) |
                     (static_cast<uint32_t>(static_cast<unsigned char>(norm[i + 1])) << 8) |
                     static_cast<uint32_t>(static_cast<unsigned char>(norm[i + 2]));
      counts[key] += 1.0f;
    }
    return counts;
  };

  auto ca = buildCounts(a_raw);
  auto cb = buildCounts(b_raw);
  if (ca.empty() || cb.empty()) {
    return 0.0f;
  }
  double dot = 0.0, na = 0.0, nb = 0.0;
  for (const auto &kv : ca) {
    na += static_cast<double>(kv.second) * kv.second;
    auto it = cb.find(kv.first);
    if (it != cb.end()) {
      dot += static_cast<double>(kv.second) * it->second;
    }
  }
  for (const auto &kv : cb) {
    nb += static_cast<double>(kv.second) * kv.second;
  }
  if (na <= 0.0 || nb <= 0.0) {
    return 0.0f;
  }
  return static_cast<float>(dot / (std::sqrt(na) * std::sqrt(nb)));
}

inline float computeNormalizedLevenshtein(const std::string &a_in,
                                          const std::string &b_in) {
  constexpr size_t kCap = 256;
  std::string a = a_in.substr(0, kCap);
  std::string b = b_in.substr(0, kCap);
  const size_t m = a.size();
  const size_t n = b.size();
  if (m == 0 && n == 0) {
    return 1.0f;
  }
  if (m == 0 || n == 0) {
    return 0.0f;
  }

  std::vector<size_t> prev(n + 1), curr(n + 1);
  for (size_t j = 0; j <= n; ++j) {
    prev[j] = j;
  }
  for (size_t i = 1; i <= m; ++i) {
    curr[0] = i;
    for (size_t j = 1; j <= n; ++j) {
      size_t cost = (std::tolower(static_cast<unsigned char>(a[i - 1])) ==
                     std::tolower(static_cast<unsigned char>(b[j - 1])))
                        ? 0
                        : 1;
      curr[j] = std::min({prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost});
    }
    std::swap(prev, curr);
  }
  size_t dist = prev[n];
  return 1.0f - static_cast<float>(dist) / static_cast<float>(std::max(m, n));
}

inline float computeTokenLCSRatio(const std::vector<std::string> &a,
                                  const std::vector<std::string> &b) {
  if (a.empty() || b.empty()) {
    return 0.0f;
  }
  constexpr size_t kCap = 128;
  const size_t m = std::min(a.size(), kCap);
  const size_t n = std::min(b.size(), kCap);
  std::vector<size_t> prev(n + 1, 0), curr(n + 1, 0);
  for (size_t i = 1; i <= m; ++i) {
    for (size_t j = 1; j <= n; ++j) {
      if (a[i - 1] == b[j - 1]) {
        curr[j] = prev[j - 1] + 1;
      } else {
        curr[j] = std::max(prev[j], curr[j - 1]);
      }
    }
    std::swap(prev, curr);
    std::fill(curr.begin(), curr.end(), 0);
  }
  return static_cast<float>(prev[n]) / static_cast<float>(std::max(m, n));
}

} // namespace detail

// Original 8 normalized pairwise lexical features comparing reference vs. student answer
inline std::vector<float>
extractPairFeaturesV1(const std::string &reference_answer,
                      const std::string &student_answer) {
  const auto ref_tokens = tokenizeNormalized(reference_answer);
  const auto stu_tokens = tokenizeNormalized(student_answer);

  std::unordered_set<std::string> ref_set(ref_tokens.begin(), ref_tokens.end());
  std::unordered_set<std::string> stu_set(stu_tokens.begin(), stu_tokens.end());

  size_t matched_unique = 0;
  for (const auto &w : stu_set) {
    if (ref_set.count(w) > 0) {
      ++matched_unique;
    }
  }

  size_t matched_total = 0;
  for (const auto &w : stu_tokens) {
    if (ref_set.count(w) > 0) {
      ++matched_total;
    }
  }

  std::unordered_set<std::string> union_set = ref_set;
  union_set.insert(stu_set.begin(), stu_set.end());

  const float ref_len = static_cast<float>(ref_tokens.size());
  const float stu_len = static_cast<float>(stu_tokens.size());
  const float ref_uniq = static_cast<float>(ref_set.size());
  const float stu_uniq = static_cast<float>(stu_set.size());

  float precision_uniq =
      (stu_uniq > 0.0f) ? static_cast<float>(matched_unique) / stu_uniq : 0.0f;
  float recall_uniq =
      (ref_uniq > 0.0f) ? static_cast<float>(matched_unique) / ref_uniq : 0.0f;
  float f1_uniq = ((precision_uniq + recall_uniq) > 1e-6f)
                      ? (2.0f * precision_uniq * recall_uniq) /
                            (precision_uniq + recall_uniq)
                      : 0.0f;
  float jaccard = (!union_set.empty())
                      ? static_cast<float>(matched_unique) /
                            static_cast<float>(union_set.size())
                      : 0.0f;
  float token_hit_rate =
      (stu_len > 0.0f) ? static_cast<float>(matched_total) / stu_len : 0.0f;
  float length_ratio = std::min(1.0f, stu_len / std::max(1.0f, ref_len));
  float norm_ref_len = std::min(1.0f, ref_len / 50.0f);
  float norm_stu_len = std::min(1.0f, stu_len / 50.0f);

  return {precision_uniq, recall_uniq,  f1_uniq,      jaccard,
          token_hit_rate, length_ratio, norm_ref_len, norm_stu_len};
}

// 16 normalized pairwise features: 8 base lexical features + 8 structural/morphological features
inline std::vector<float>
extractPairFeatures(const std::string &reference_answer,
                    const std::string &student_answer) {
  const auto ref_clean = stripStopTags(reference_answer);
  const auto stu_clean = stripStopTags(student_answer);
  const auto ref_tokens = tokenizeNormalized(ref_clean);
  const auto stu_tokens = tokenizeNormalized(stu_clean);

  std::vector<float> base = extractPairFeaturesV1(ref_clean, stu_clean);

  // 9. Stemmed token F1
  std::unordered_set<std::string> ref_stems, stu_stems;
  for (const auto &t : ref_tokens) {
    ref_stems.insert(detail::lightStem(t));
  }
  for (const auto &t : stu_tokens) {
    stu_stems.insert(detail::lightStem(t));
  }
  float stem_f1 = detail::computeSetF1(ref_stems, stu_stems);

  // 10. Bigram F1
  std::unordered_set<std::string> ref_bi, stu_bi;
  for (size_t i = 0; i + 1 < ref_tokens.size(); ++i) {
    ref_bi.insert(ref_tokens[i] + "_" + ref_tokens[i + 1]);
  }
  for (size_t i = 0; i + 1 < stu_tokens.size(); ++i) {
    stu_bi.insert(stu_tokens[i] + "_" + stu_tokens[i + 1]);
  }
  float bigram_f1 = detail::computeSetF1(ref_bi, stu_bi);

  // 11. Character 3-gram cosine similarity
  float char3_cos = detail::computeChar3GramCosine(ref_clean, stu_clean);

  // 12. Normalized Levenshtein similarity
  float lev_sim = detail::computeNormalizedLevenshtein(ref_clean, stu_clean);

  // 13. Token LCS ratio
  float lcs_ratio = detail::computeTokenLCSRatio(ref_tokens, stu_tokens);

  // 14. Numeric token consistency
  std::unordered_set<std::string> ref_nums, stu_nums;
  for (const auto &t : ref_tokens) {
    if (detail::isNumericToken(t)) {
      ref_nums.insert(t);
    }
  }
  for (const auto &t : stu_tokens) {
    if (detail::isNumericToken(t)) {
      stu_nums.insert(t);
    }
  }
  float num_match = 0.0f;
  if (!ref_nums.empty() || !stu_nums.empty()) {
    num_match = detail::computeSetF1(ref_nums, stu_nums);
  }

  // 15. Negation mismatch indicator (0.0 if consistent, 1.0 if mismatched)
  bool ref_neg = false, stu_neg = false;
  for (const auto &t : ref_tokens) {
    if (detail::isNegationToken(t)) {
      ref_neg = true;
      break;
    }
  }
  for (const auto &t : stu_tokens) {
    if (detail::isNegationToken(t)) {
      stu_neg = true;
      break;
    }
  }
  float neg_mismatch = (ref_neg != stu_neg) ? 1.0f : 0.0f;

  // 16. Symmetric length difference ratio
  float rlen = static_cast<float>(ref_tokens.size());
  float slen = static_cast<float>(stu_tokens.size());
  float len_diff_ratio =
      (rlen + slen > 0.0f) ? std::abs(rlen - slen) / (rlen + slen) : 0.0f;

  base.reserve(kNumFeatures);
  base.push_back(stem_f1);
  base.push_back(bigram_f1);
  base.push_back(char3_cos);
  base.push_back(lev_sim);
  base.push_back(lcs_ratio);
  base.push_back(num_match);
  base.push_back(neg_mismatch);
  base.push_back(len_diff_ratio);
  return base;
}

struct AnswerGraderNetImpl : torch::nn::Module {
  torch::nn::Linear fc1{nullptr}, fc2{nullptr}, fc3{nullptr}, out{nullptr};
  torch::nn::GELU gelu{nullptr};
  torch::nn::SiLU silu{nullptr};
  torch::nn::Dropout drop{nullptr};
  int64_t input_dim_{kNumFeatures};
  int64_t hidden_dim_{64};

  AnswerGraderNetImpl(int64_t in_dim = kNumFeatures, int64_t hidden = 64)
      : fc1(register_module("fc1", torch::nn::Linear(in_dim, hidden))),
        fc2(register_module("fc2", torch::nn::Linear(hidden, hidden / 2))),
        fc3(register_module("fc3", torch::nn::Linear(hidden / 2, 16))),
        out(register_module("out", torch::nn::Linear(16, 1))),
        gelu(register_module("gelu", torch::nn::GELU())),
        silu(register_module("silu", torch::nn::SiLU())),
        drop(register_module("drop", torch::nn::Dropout(0.15))),
        input_dim_(in_dim),
        hidden_dim_(hidden) {}

  // Returns predicted similarity/grade in [0.0, 1.0]
  torch::Tensor forward(torch::Tensor x) {
    x = drop(gelu(fc1(x)));
    x = drop(silu(fc2(x)));
    x = silu(fc3(x));
    return torch::sigmoid(out(x));
  }
};
TORCH_MODULE(AnswerGraderNet);

inline void saveGraderBinary(const AnswerGraderNet &model,
                             const std::string &path, float current_lr,
                             int32_t epoch = 0, float val_loss = 0.0f,
                             uint32_t feature_version = 2,
                             uint32_t model_version = 2) {
  namespace fs = std::filesystem;
  fs::path target(path);
  if (target.has_parent_path() && !target.parent_path().empty()) {
    std::error_code ec;
    fs::create_directories(target.parent_path(), ec);
  }
  const std::string tmp_path = path + ".tmp";

  {
    std::ofstream out_file(tmp_path, std::ios::binary | std::ios::trunc);
    if (!out_file.is_open()) {
      throw std::runtime_error("Cannot open temp model file for writing: " +
                               tmp_path);
    }

    CheckpointHeader hdr;
    hdr.magic = kBinaryMagic;
    hdr.version = kBinaryVersion;
    hdr.learning_rate = current_lr;
    hdr.input_dim = model->input_dim_;
    hdr.hidden_dim = model->hidden_dim_;
    hdr.feature_version = feature_version;
    hdr.model_version = model_version;
    hdr.epoch = epoch;
    hdr.val_loss = val_loss;

    out_file.write(reinterpret_cast<const char *>(&hdr.magic),
                   sizeof(hdr.magic));
    out_file.write(reinterpret_cast<const char *>(&hdr.version),
                   sizeof(hdr.version));
    out_file.write(reinterpret_cast<const char *>(&hdr.learning_rate),
                   sizeof(hdr.learning_rate));
    out_file.write(reinterpret_cast<const char *>(&hdr.input_dim),
                   sizeof(hdr.input_dim));
    out_file.write(reinterpret_cast<const char *>(&hdr.hidden_dim),
                   sizeof(hdr.hidden_dim));
    out_file.write(reinterpret_cast<const char *>(&hdr.feature_version),
                   sizeof(hdr.feature_version));
    out_file.write(reinterpret_cast<const char *>(&hdr.model_version),
                   sizeof(hdr.model_version));
    out_file.write(reinterpret_cast<const char *>(&hdr.epoch),
                   sizeof(hdr.epoch));
    out_file.write(reinterpret_cast<const char *>(&hdr.val_loss),
                   sizeof(hdr.val_loss));

    const auto params = model->named_parameters(/*recurse=*/true);
    uint32_t param_count = static_cast<uint32_t>(params.size());
    out_file.write(reinterpret_cast<const char *>(&param_count),
                   sizeof(param_count));

    for (const auto &kv : params) {
      const std::string &name = kv.key();
      torch::Tensor tensor =
          kv.value().detach().cpu().contiguous().to(torch::kFloat32);

      uint32_t name_len = static_cast<uint32_t>(name.size());
      out_file.write(reinterpret_cast<const char *>(&name_len),
                     sizeof(name_len));
      out_file.write(name.data(), name_len);

      int64_t ndim = tensor.dim();
      out_file.write(reinterpret_cast<const char *>(&ndim), sizeof(ndim));
      for (int64_t d = 0; d < ndim; ++d) {
        int64_t dim_size = tensor.size(d);
        out_file.write(reinterpret_cast<const char *>(&dim_size),
                       sizeof(dim_size));
      }

      int64_t numel = tensor.numel();
      out_file.write(reinterpret_cast<const char *>(&numel), sizeof(numel));
      out_file.write(reinterpret_cast<const char *>(tensor.data_ptr<float>()),
                     static_cast<std::streamsize>(numel * sizeof(float)));
    }

    out_file.flush();
    if (!out_file) {
      throw std::runtime_error("Failed writing checkpoint data to " + tmp_path);
    }
  }

  std::error_code ec;
  fs::rename(tmp_path, target, ec);
  if (ec) {
    fs::remove(tmp_path, ec);
    throw std::runtime_error("Atomic checkpoint rename failed: " +
                             ec.message());
  }
}

inline bool loadGraderBinary(AnswerGraderNet &model, const std::string &path,
                             float &out_lr,
                             CheckpointHeader *out_header = nullptr) {
  std::ifstream in_file(path, std::ios::binary);
  if (!in_file.is_open()) {
    return false;
  }

  uint32_t magic = 0, version = 0, param_count = 0;
  in_file.read(reinterpret_cast<char *>(&magic), sizeof(magic));
  in_file.read(reinterpret_cast<char *>(&version), sizeof(version));
  in_file.read(reinterpret_cast<char *>(&out_lr), sizeof(out_lr));

  if (!in_file || magic != kBinaryMagic || (version != 1 && version != 2)) {
    std::cerr << "[ERROR] Invalid binary header in " << path << "\n";
    return false;
  }

  CheckpointHeader hdr;
  hdr.magic = magic;
  hdr.version = version;
  hdr.learning_rate = out_lr;

  if (version == 2) {
    in_file.read(reinterpret_cast<char *>(&hdr.input_dim),
                 sizeof(hdr.input_dim));
    in_file.read(reinterpret_cast<char *>(&hdr.hidden_dim),
                 sizeof(hdr.hidden_dim));
    in_file.read(reinterpret_cast<char *>(&hdr.feature_version),
                 sizeof(hdr.feature_version));
    in_file.read(reinterpret_cast<char *>(&hdr.model_version),
                 sizeof(hdr.model_version));
    in_file.read(reinterpret_cast<char *>(&hdr.epoch), sizeof(hdr.epoch));
    in_file.read(reinterpret_cast<char *>(&hdr.val_loss),
                 sizeof(hdr.val_loss));
    if (!in_file || hdr.input_dim != model->input_dim_ ||
        hdr.hidden_dim != model->hidden_dim_) {
      std::cerr << "[ERROR] Model dimension mismatch in " << path
                << " (expected in=" << model->input_dim_
                << ", hidden=" << model->hidden_dim_
                << ", got in=" << hdr.input_dim
                << ", hidden=" << hdr.hidden_dim << ")\n";
      return false;
    }
  } else {
    hdr.input_dim = kNumFeaturesV1;
    hdr.hidden_dim = 64;
    hdr.feature_version = 1;
    hdr.model_version = 1;
    if (model->input_dim_ != kNumFeaturesV1) {
      std::cerr << "[ERROR] Legacy v1 checkpoint requires input_dim=8\n";
      return false;
    }
  }

  in_file.read(reinterpret_cast<char *>(&param_count), sizeof(param_count));
  if (!in_file || param_count == 0 || param_count > 1024) {
    std::cerr << "[ERROR] Corrupt param_count in " << path << "\n";
    return false;
  }

  std::unordered_map<std::string, torch::Tensor> param_map;
  for (const auto &kv : model->named_parameters(/*recurse=*/true)) {
    param_map[kv.key()] = kv.value();
  }
  if (param_count != param_map.size()) {
    std::cerr << "[ERROR] Parameter count mismatch in " << path << "\n";
    return false;
  }

  torch::NoGradGuard no_grad;
  for (uint32_t i = 0; i < param_count; ++i) {
    uint32_t name_len = 0;
    in_file.read(reinterpret_cast<char *>(&name_len), sizeof(name_len));
    if (!in_file || name_len == 0 || name_len > 1024) {
      return false;
    }
    std::string name(name_len, '\0');
    in_file.read(name.data(), name_len);

    int64_t ndim = 0;
    in_file.read(reinterpret_cast<char *>(&ndim), sizeof(ndim));
    if (!in_file || ndim <= 0 || ndim > 8) {
      return false;
    }
    std::vector<int64_t> shape(static_cast<size_t>(ndim));
    for (int64_t d = 0; d < ndim; ++d) {
      in_file.read(reinterpret_cast<char *>(&shape[static_cast<size_t>(d)]),
                   sizeof(int64_t));
    }

    int64_t numel = 0;
    in_file.read(reinterpret_cast<char *>(&numel), sizeof(numel));
    if (!in_file || numel <= 0 || numel > 10'000'000) {
      return false;
    }
    std::vector<float> buffer(static_cast<size_t>(numel));
    in_file.read(reinterpret_cast<char *>(buffer.data()),
                 static_cast<std::streamsize>(numel * sizeof(float)));

    auto it = param_map.find(name);
    if (it == param_map.end() || it->second.numel() != numel ||
        it->second.sizes() != torch::IntArrayRef(shape)) {
      std::cerr << "[ERROR] Tensor shape/name mismatch for " << name << "\n";
      return false;
    }

    for (float v : buffer) {
      if (!std::isfinite(v)) {
        std::cerr << "[ERROR] Non-finite weight detected in " << name << "\n";
        return false;
      }
    }

    torch::Tensor loaded =
        torch::from_blob(buffer.data(), shape, torch::kFloat32)
            .to(it->second.device())
            .to(it->second.dtype())
            .clone();
    it->second.copy_(loaded);
  }

  if (!in_file) {
    return false;
  }
  if (out_header) {
    *out_header = hdr;
  }
  return true;
}

inline InferenceResult inferSimilarity(AnswerGraderNet &model,
                                       const std::string &reference_answer,
                                       const std::string &student_answer,
                                       int64_t feature_version = 2,
                                       torch::Device device = torch::kCPU) {
  InferenceResult res;
  const std::string ref_norm = normalizeWhitespace(reference_answer);
  const std::string stu_norm = normalizeWhitespace(student_answer);

  if (ref_norm.empty() || stu_norm.empty()) {
    res.error_code = "EMPTY_INPUT";
    res.error_message = "Both reference_answer and student_answer must be non-empty.";
    return res;
  }
  if (ref_norm.size() > kMaxInputChars || stu_norm.size() > kMaxInputChars) {
    res.error_code = "INPUT_TOO_LONG";
    res.error_message = "Input exceeds maximum allowed character limit (" +
                        std::to_string(kMaxInputChars) + ").";
    return res;
  }

  // Reject inputs that contain no alphanumeric characters at all
  const auto ref_tokens = tokenizeNormalized(ref_norm);
  const auto stu_tokens = tokenizeNormalized(stu_norm);
  if (ref_tokens.empty() || stu_tokens.empty()) {
    res.error_code = "UNSUPPORTED_INPUT";
    res.error_message =
        "Inputs must contain at least one alphanumeric token.";
    return res;
  }

  std::vector<float> feats =
      (feature_version == 1) ? extractPairFeaturesV1(ref_norm, stu_norm)
                             : extractPairFeatures(ref_norm, stu_norm);

  if (static_cast<int64_t>(feats.size()) != model->input_dim_) {
    res.error_code = "DIMENSION_MISMATCH";
    res.error_message = "Feature dimension mismatch with loaded ANN model.";
    return res;
  }

  for (float f : feats) {
    if (!std::isfinite(f)) {
      res.error_code = "INVALID_FEATURES";
      res.error_message = "Extracted feature vector contains non-finite values.";
      return res;
    }
  }

  try {
    torch::NoGradGuard no_grad;
    model->eval();
    torch::Tensor x =
        torch::from_blob(feats.data(), {1, model->input_dim_}, torch::kFloat32)
            .to(device)
            .clone();
    torch::Tensor y = model->forward(x);
    if (y.numel() != 1) {
      res.error_code = "INVALID_OUTPUT_SHAPE";
      res.error_message = "Model output tensor shape is invalid.";
      return res;
    }
    float val = y.item<float>();
    if (!std::isfinite(val)) {
      res.error_code = "NON_FINITE_OUTPUT";
      res.error_message = "Model produced a non-finite similarity score.";
      return res;
    }
    res.ok = true;
    res.similarity = std::clamp(val, 0.0f, 1.0f);
    return res;
  } catch (const std::exception &ex) {
    res.error_code = "INFERENCE_ERROR";
    res.error_message = ex.what();
    return res;
  }
}

} // namespace grader

#endif // ANSWER_GRADER_ANN_HPP
