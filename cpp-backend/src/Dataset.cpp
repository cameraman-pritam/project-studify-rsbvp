#include "ann/Dataset.hpp"
#include <fstream>
#include <sstream>
#include <iostream>
#include <algorithm>
#include <random>

namespace ann {
namespace data {

vctr createOneHotVector(int label, int classes) {
    vctr one_hot(classes, zero);
    if (label >= 0 && label < classes) {
        one_hot[label] = one;
    }
    return one_hot;
}

bool loadCSV(const std::string& filename,
             std::vector<vctr>& inputs,
             std::vector<vctr>& actuals,
             size_t numClasses,
             float normFactor,
             size_t maxSamples) {
    std::ifstream file(filename);
    if (!file.is_open()) {
        std::cerr << "[ERROR] Could not open dataset file: " << filename << "\n";
        return false;
    }

    std::string line;
    size_t count = 0;

    while (std::getline(file, line)) {
        if (line.empty()) continue;

        std::stringstream ss(line);
        std::string value;

        // First column: label
        if (!std::getline(ss, value, ',')) continue;
        int label = 0;
        try {
            label = std::stoi(value);
        } catch (...) {
            continue; // Skip header line if present
        }

        // Remaining columns: feature values
        vctr features;
        while (std::getline(ss, value, ',')) {
            try {
                float val = std::stof(value);
                features.push_back(normFactor > zero ? (val / normFactor) : val);
            } catch (...) {
                features.push_back(zero);
            }
        }

        inputs.push_back(std::move(features));
        actuals.push_back(createOneHotVector(label, static_cast<int>(numClasses)));

        ++count;
        if (maxSamples > 0 && count >= maxSamples) {
            break;
        }

        if (count % 10000 == 0) {
            std::cout << "Loaded " << count << " samples...\n";
        }
    }

    std::cout << "Total samples successfully loaded: " << count << "\n";
    return true;
}

void trainTestSplit(const std::vector<vctr>& allInputs,
                    const std::vector<vctr>& allTargets,
                    std::vector<vctr>& trainX,
                    std::vector<vctr>& trainY,
                    std::vector<vctr>& testX,
                    std::vector<vctr>& testY,
                    float testRatio) {
    size_t total = allInputs.size();
    size_t testCount = static_cast<size_t>(static_cast<float>(total) * testRatio);
    size_t trainCount = total - testCount;

    std::vector<size_t> indices(total);
    for (size_t i = 0; i < total; ++i) indices[i] = i;

    std::mt19937 g(42);
    std::shuffle(indices.begin(), indices.end(), g);

    trainX.reserve(trainCount);
    trainY.reserve(trainCount);
    testX.reserve(testCount);
    testY.reserve(testCount);

    for (size_t i = 0; i < trainCount; ++i) {
        trainX.push_back(allInputs[indices[i]]);
        trainY.push_back(allTargets[indices[i]]);
    }
    for (size_t i = trainCount; i < total; ++i) {
        testX.push_back(allInputs[indices[i]]);
        testY.push_back(allTargets[indices[i]]);
    }
}

} // namespace data
} // namespace ann
