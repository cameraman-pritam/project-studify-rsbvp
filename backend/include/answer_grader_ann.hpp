#ifndef ANSWER_GRADER_ANN_HPP
#define ANSWER_GRADER_ANN_HPP

#include <algorithm>
#include <cctype>
#include <cstdint>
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

// Extracts 8 normalized pairwise features comparing reference vs. student
// answer
inline std::vector<float>
extractPairFeatures(const std::string &reference_answer,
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

constexpr int64_t kNumFeatures = 8;

struct AnswerGraderNetImpl : torch::nn::Module {
  torch::nn::Linear fc1{nullptr}, fc2{nullptr}, fc3{nullptr}, out{nullptr};
  torch::nn::GELU gelu{nullptr};
  torch::nn::SiLU silu{nullptr};

  AnswerGraderNetImpl(int64_t in_dim = kNumFeatures, int64_t hidden = 64)
      : fc1(register_module("fc1", torch::nn::Linear(in_dim, hidden))),
        fc2(register_module("fc2", torch::nn::Linear(hidden, hidden / 2))),
        fc3(register_module("fc3", torch::nn::Linear(hidden / 2, 16))),
        out(register_module("out", torch::nn::Linear(16, 1))),
        gelu(register_module("gelu", torch::nn::GELU())),
        silu(register_module("silu", torch::nn::SiLU())) {}

  // Returns predicted similarity/grade in [0.0, 1.0]
  torch::Tensor forward(torch::Tensor x) {
    x = gelu(fc1(x));
    x = silu(fc2(x));
    x = silu(fc3(x));
    return torch::sigmoid(out(x));
  }
};
TORCH_MODULE(AnswerGraderNet);

inline void saveGraderBinary(const AnswerGraderNet &model,
                             const std::string &path, float current_lr) {
  std::ofstream out_file(path, std::ios::binary);
  if (!out_file.is_open()) {
    throw std::runtime_error("Cannot open model file for writing: " + path);
  }

  constexpr uint32_t kMagic = 0x41534147; // "ASAG"
  constexpr uint32_t kVersion = 1;
  out_file.write(reinterpret_cast<const char *>(&kMagic), sizeof(kMagic));
  out_file.write(reinterpret_cast<const char *>(&kVersion), sizeof(kVersion));
  out_file.write(reinterpret_cast<const char *>(&current_lr),
                 sizeof(current_lr));

  const auto params = model->named_parameters(/*recurse=*/true);
  uint32_t param_count = static_cast<uint32_t>(params.size());
  out_file.write(reinterpret_cast<const char *>(&param_count),
                 sizeof(param_count));

  for (const auto &kv : params) {
    const std::string &name = kv.key();
    torch::Tensor tensor =
        kv.value().detach().cpu().contiguous().to(torch::kFloat32);

    uint32_t name_len = static_cast<uint32_t>(name.size());
    out_file.write(reinterpret_cast<const char *>(&name_len), sizeof(name_len));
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
}

inline bool loadGraderBinary(AnswerGraderNet &model, const std::string &path,
                             float &out_lr) {
  std::ifstream in_file(path, std::ios::binary);
  if (!in_file.is_open()) {
    return false;
  }

  constexpr uint32_t kMagic = 0x41534147;
  constexpr uint32_t kVersion = 1;
  uint32_t magic = 0, version = 0, param_count = 0;

  in_file.read(reinterpret_cast<char *>(&magic), sizeof(magic));
  in_file.read(reinterpret_cast<char *>(&version), sizeof(version));
  in_file.read(reinterpret_cast<char *>(&out_lr), sizeof(out_lr));
  in_file.read(reinterpret_cast<char *>(&param_count), sizeof(param_count));

  if (!in_file || magic != kMagic || version != kVersion) {
    std::cerr << "[ERROR] Invalid binary header in " << path << "\n";
    return false;
  }

  std::unordered_map<std::string, torch::Tensor> param_map;
  for (const auto &kv : model->named_parameters(/*recurse=*/true)) {
    param_map[kv.key()] = kv.value();
  }

  torch::NoGradGuard no_grad;
  for (uint32_t i = 0; i < param_count; ++i) {
    uint32_t name_len = 0;
    in_file.read(reinterpret_cast<char *>(&name_len), sizeof(name_len));
    std::string name(name_len, '\0');
    in_file.read(name.data(), name_len);

    int64_t ndim = 0;
    in_file.read(reinterpret_cast<char *>(&ndim), sizeof(ndim));
    std::vector<int64_t> shape(static_cast<size_t>(ndim));
    for (int64_t d = 0; d < ndim; ++d) {
      in_file.read(reinterpret_cast<char *>(&shape[static_cast<size_t>(d)]),
                   sizeof(int64_t));
    }

    int64_t numel = 0;
    in_file.read(reinterpret_cast<char *>(&numel), sizeof(numel));
    std::vector<float> buffer(static_cast<size_t>(numel));
    in_file.read(reinterpret_cast<char *>(buffer.data()),
                 static_cast<std::streamsize>(numel * sizeof(float)));

    auto it = param_map.find(name);
    if (it == param_map.end() || it->second.numel() != numel) {
      std::cerr << "[ERROR] Tensor shape/name mismatch for " << name << "\n";
      return false;
    }

    torch::Tensor loaded =
        torch::from_blob(buffer.data(), shape, torch::kFloat32)
            .to(it->second.device())
            .to(it->second.dtype())
            .clone();
    it->second.copy_(loaded);
  }

  return static_cast<bool>(in_file);
}

} // namespace grader

#endif // ANSWER_GRADER_ANN_HPP