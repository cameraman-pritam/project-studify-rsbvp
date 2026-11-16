#pragma once

#include "Types.hpp"
#include <string>
#include <vector>

namespace ann {
namespace data {

vctr createOneHotVector(int label, int classes = 10);

bool loadCSV(const std::string& filename,
             std::vector<vctr>& inputs,
             std::vector<vctr>& actuals,
             size_t numClasses = 10,
             float normFactor = 255.0F,
             size_t maxSamples = 0);

void trainTestSplit(const std::vector<vctr>& allInputs,
                    const std::vector<vctr>& allTargets,
                    std::vector<vctr>& trainX,
                    std::vector<vctr>& trainY,
                    std::vector<vctr>& testX,
                    std::vector<vctr>& testY,
                    float testRatio = 0.2F);

} // namespace data
} // namespace ann
