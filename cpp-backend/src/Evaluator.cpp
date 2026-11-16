#include "ann/Evaluator.hpp"
#include <sstream>
#include <regex>
#include <unordered_set>
#include <algorithm>
#include <cmath>

namespace ann {
namespace studify {

namespace {

std::vector<std::string> tokenize(const std::string& str) {
    std::string clean = str;
    std::transform(clean.begin(), clean.end(), clean.begin(), [](unsigned char c) {
        return std::isalnum(c) ? std::tolower(c) : ' ';
    });
    std::stringstream ss(clean);
    std::string token;
    std::vector<std::string> tokens;
    while (ss >> token) {
        tokens.push_back(token);
    }
    return tokens;
}

std::vector<float> extractNumbers(const std::string& str) {
    std::vector<float> nums;
    std::regex numRegex(R"([-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?)");
    auto words_begin = std::sregex_iterator(str.begin(), str.end(), numRegex);
    auto words_end = std::sregex_iterator();

    for (std::sregex_iterator i = words_begin; i != words_end; ++i) {
        std::smatch match = *i;
        try {
            nums.push_back(std::stof(match.str()));
        } catch (...) {}
    }
    return nums;
}

} // anonymous namespace

AnswerEvaluator::AnswerEvaluator() {
    // 8 Input features -> 16 hidden -> 8 hidden -> 1 Output (Sigmoid: Score in [0, 1])
    model_.addLayer(Layer(8, 16, ActivationType::LeakyReLU, InitMethod::He));
    model_.addLayer(Layer(16, 8, ActivationType::LeakyReLU, InitMethod::He));
    model_.addLayer(Layer(8, 1, ActivationType::Sigmoid, InitMethod::Xavier));
}

vctr AnswerEvaluator::extractFeatures(const std::string& studentAns,
                                     const std::string& referenceAns,
                                     const std::string& expectedUnit) const {
    vctr feats(8, zero);

    auto studentTokens = tokenize(studentAns);
    auto refTokens = tokenize(referenceAns);

    if (studentTokens.empty() || refTokens.empty()) {
        return feats;
    }

    // 1. Jaccard Token Overlap
    std::unordered_set<std::string> setRef(refTokens.begin(), refTokens.end());
    std::unordered_set<std::string> setStudent(studentTokens.begin(), studentTokens.end());

    size_t intersectionCount = 0;
    for (const auto& token : setStudent) {
        if (setRef.count(token)) intersectionCount++;
    }
    std::unordered_set<std::string> setUnion = setRef;
    setUnion.insert(setStudent.begin(), setStudent.end());
    feats[0] = setUnion.empty() ? zero : (static_cast<float>(intersectionCount) / static_cast<float>(setUnion.size()));

    // 2. Token Count Ratio
    feats[1] = std::min(one, static_cast<float>(studentTokens.size()) / static_cast<float>(refTokens.size()));

    // 3. String Length Ratio
    float lenRatio = refTokens.empty() ? zero : (static_cast<float>(studentAns.length()) / static_cast<float>(referenceAns.length()));
    feats[2] = std::clamp(lenRatio, zero, 2.0F) / 2.0F;

    // 4. Numerical Accuracy
    auto studentNums = extractNumbers(studentAns);
    auto refNums = extractNumbers(referenceAns);
    if (!studentNums.empty() && !refNums.empty()) {
        float sNum = studentNums[0];
        float rNum = refNums[0];
        float absDiff = std::abs(sNum - rNum);
        float denom = std::max(0.001F, std::abs(rNum));
        float relError = absDiff / denom;
        feats[3] = std::max(zero, one - relError); // 1.0 for perfect number match
        feats[4] = ((sNum >= zero && rNum >= zero) || (sNum < zero && rNum < zero)) ? one : zero; // Sign match
    } else {
        feats[3] = feats[0]; // Fall back to word overlap if purely textual
        feats[4] = one;
    }

    // 5. Unit Presence
    if (!expectedUnit.empty()) {
        std::string lowerStud = studentAns;
        std::string lowerUnit = expectedUnit;
        std::transform(lowerStud.begin(), lowerStud.end(), lowerStud.begin(), ::tolower);
        std::transform(lowerUnit.begin(), lowerUnit.end(), lowerUnit.begin(), ::tolower);
        feats[5] = (lowerStud.find(lowerUnit) != std::string::npos) ? one : zero;
    } else {
        feats[5] = one;
    }

    // 6. Keyword Presence
    feats[6] = (refTokens.size() > 0 && intersectionCount == refTokens.size()) ? one : zero;

    // 7. Non-empty Answer Penalty
    feats[7] = studentAns.length() >= 2 ? one : zero;

    return feats;
}

EvaluationResult AnswerEvaluator::evaluate(const std::string& studentAns,
                                          const std::string& referenceAns,
                                          const std::string& expectedUnit) {
    vctr feats = extractFeatures(studentAns, referenceAns, expectedUnit);
    vctr out = model_.forward(feats);

    float rawScore = out.empty() ? zero : out[0];
    
    // Heuristic boost if numerical match is exact and units match
    if (feats[3] >= 0.99F && feats[5] == one) {
        rawScore = std::max(rawScore, 0.95F);
    }

    EvaluationResult res;
    res.score = std::clamp(rawScore, zero, one);
    res.isCorrect = res.score >= 0.65F;
    res.extractedFeatures = feats;

    if (res.score >= 0.85F) {
        res.errorCategory = "Mastered";
        res.bktMasteryDelta = 0.15F;
    } else if (res.score >= 0.50F) {
        res.errorCategory = "Calculation Slip / Incomplete Explanation";
        res.bktMasteryDelta = 0.04F;
    } else {
        res.errorCategory = "Foundational Prerequisite Gap";
        res.bktMasteryDelta = -0.12F;
    }

    return res;
}

void AnswerEvaluator::trainOnExamples(const std::vector<std::string>& studentAnswers,
                                     const std::vector<std::string>& referenceAnswers,
                                     const std::vector<float>& groundTruthScores,
                                     int epochs,
                                     float lr) {
    std::vector<vctr> inputs;
    std::vector<vctr> targets;

    for (size_t i = 0; i < studentAnswers.size(); ++i) {
        inputs.push_back(extractFeatures(studentAnswers[i], referenceAnswers[i]));
        targets.push_back({groundTruthScores[i]});
    }

    model_.train(inputs, targets, epochs, lr, LossType::MSE, false);
}

} // namespace studify
} // namespace ann
