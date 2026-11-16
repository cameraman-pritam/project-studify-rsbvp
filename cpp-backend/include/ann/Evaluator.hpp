#pragma once

#include "Types.hpp"
#include "NeuralNetwork.hpp"
#include <string>

namespace ann {
namespace studify {

struct EvaluationResult {
    float score;
    bool isCorrect;
    std::string errorCategory;
    float bktMasteryDelta;
    vctr extractedFeatures;
};

class AnswerEvaluator {
public:
    AnswerEvaluator();

    vctr extractFeatures(const std::string& studentAns,
                         const std::string& referenceAns,
                         const std::string& expectedUnit = "") const;

    EvaluationResult evaluate(const std::string& studentAns,
                              const std::string& referenceAns,
                              const std::string& expectedUnit = "");

    void trainOnExamples(const std::vector<std::string>& studentAnswers,
                         const std::vector<std::string>& referenceAnswers,
                         const std::vector<float>& groundTruthScores,
                         int epochs = 200,
                         float lr = 0.05F);

    NeuralNetwork& model() { return model_; }
    const NeuralNetwork& model() const { return model_; }

private:
    NeuralNetwork model_;
};

} // namespace studify
} // namespace ann
