#include "answer_grader_ann.hpp"
#include "dataset_pipeline.hpp"
#include <filesystem>
#include <gtest/gtest.h>

namespace fs = std::filesystem;

TEST(AnnDatasetTest, ParsesMohlerWithoutLeakageOrDerivedDuplication) {
  fs::path mohler = fs::path("backend/datasets/MohlerASAG");
  if (!fs::exists(mohler)) {
    mohler = fs::path("../datasets/MohlerASAG");
  }
  ASSERT_TRUE(fs::exists(mohler));

  auto splits = grader::dataset::loadAndPrepareDatasets(mohler, 2, 42, false);
  EXPECT_TRUE(splits.report.leakage_check_passed);
  EXPECT_EQ(splits.report.files_loaded.size(), 2u); // raw-ce + raw-oe only
  EXPECT_EQ(splits.report.valid_raw_rows, 2442u);
  EXPECT_EQ(splits.report.malformed_rows, 0u);
  EXPECT_GT(splits.report.duplicate_pairs_merged, 0u);
  EXPECT_GT(splits.train.size(), 1000u);
  EXPECT_GT(splits.val.size(), 100u);
  EXPECT_GT(splits.test.size(), 100u);
}

TEST(AnnInferenceTest, CheckpointRoundTripAndEdgeCases) {
  grader::AnswerGraderNet model(grader::kNumFeatures, 64);
  const std::string tmp_path = "/tmp/studify_test_model.bin";
  grader::saveGraderBinary(model, tmp_path, 0.002f, 5, 0.035f, 2, 2);

  grader::AnswerGraderNet loaded(grader::kNumFeatures, 64);
  float lr = 0.0f;
  grader::CheckpointHeader hdr;
  ASSERT_TRUE(grader::loadGraderBinary(loaded, tmp_path, lr, &hdr));
  EXPECT_EQ(hdr.epoch, 5);
  EXPECT_NEAR(lr, 0.002f, 1e-6f);

  // Identical answers
  auto same_res = grader::inferSimilarity(
      loaded, "To simulate the behavior of a software product.",
      "To simulate the behavior of a software product.");
  EXPECT_TRUE(same_res.ok);
  EXPECT_GE(same_res.similarity, 0.0f);
  EXPECT_LE(same_res.similarity, 1.0f);

  // Empty & invalid punctuation-only inputs rejected safely
  auto empty_res = grader::inferSimilarity(loaded, "", "some answer");
  EXPECT_FALSE(empty_res.ok);
  EXPECT_EQ(empty_res.error_code, "EMPTY_INPUT");

  auto sym_res = grader::inferSimilarity(loaded, "!!! ???", "valid answer");
  EXPECT_FALSE(sym_res.ok);
  EXPECT_EQ(sym_res.error_code, "UNSUPPORTED_INPUT");

  std::string huge(20000, 'a');
  auto long_res = grader::inferSimilarity(loaded, huge, "short");
  EXPECT_FALSE(long_res.ok);
  EXPECT_EQ(long_res.error_code, "INPUT_TOO_LONG");

  fs::remove(tmp_path);
}

TEST(AnnInferenceTest, TrainedModelScoresIdenticalHigherThanUnrelated) {
  std::string model_path = "backend/models/grader_model.bin";
  if (!fs::exists(model_path)) {
    model_path = "../models/grader_model.bin";
  }
  ASSERT_TRUE(fs::exists(model_path));

  grader::AnswerGraderNet model(grader::kNumFeatures, 64);
  float lr = 0.0f;
  ASSERT_TRUE(grader::loadGraderBinary(model, model_path, lr));

  auto identical = grader::inferSimilarity(
      model,
      "A binary search tree stores smaller keys in the left subtree and larger keys in the right subtree.",
      "A binary search tree stores smaller keys in the left subtree and larger keys in the right subtree.");
  auto paraphrase = grader::inferSimilarity(
      model,
      "A binary search tree stores smaller keys in the left subtree and larger keys in the right subtree.",
      "In a binary search tree, left child nodes hold smaller keys while right child nodes hold greater keys.");
  auto unrelated = grader::inferSimilarity(
      model,
      "A binary search tree stores smaller keys in the left subtree and larger keys in the right subtree.",
      "Photosynthesis converts sunlight into chemical energy inside chloroplasts.");

  ASSERT_TRUE(identical.ok);
  ASSERT_TRUE(paraphrase.ok);
  ASSERT_TRUE(unrelated.ok);
  EXPECT_GT(identical.similarity, paraphrase.similarity);
  EXPECT_GT(paraphrase.similarity, unrelated.similarity);
  EXPECT_GT(identical.similarity, 0.85f);
  EXPECT_LT(unrelated.similarity, 0.60f);
}
