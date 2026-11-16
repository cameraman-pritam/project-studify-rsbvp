#include "ann/Initializer.hpp"
#include <random>
#include <cmath>

namespace ann {
namespace init {

mtrx initMatrix(size_t rows, size_t cols, InitMethod method, unsigned int seed) {
    mtrx m(rows, vctr(cols, zero));
    std::mt19937 gen(seed);

    if (method == InitMethod::He) {
        float stddev = std::sqrt(2.0F / static_cast<float>(cols));
        std::normal_distribution<float> dis(0.0F, stddev);
        for (auto& row : m) {
            for (auto& val : row) {
                val = dis(gen);
            }
        }
    } else if (method == InitMethod::Xavier) {
        float limit = std::sqrt(6.0F / static_cast<float>(rows + cols));
        std::uniform_real_distribution<float> dis(-limit, limit);
        for (auto& row : m) {
            for (auto& val : row) {
                val = dis(gen);
            }
        }
    } else {
        std::uniform_real_distribution<float> dis(-0.1F, 0.1F);
        for (auto& row : m) {
            for (auto& val : row) {
                val = dis(gen);
            }
        }
    }
    return m;
}

vctr initVector(size_t size, float value) {
    return vctr(size, value);
}

vctr initVectorRandom(size_t size, float minVal, float maxVal, unsigned int seed) {
    vctr v(size, zero);
    std::mt19937 gen(seed);
    std::uniform_real_distribution<float> dis(minVal, maxVal);
    for (auto& val : v) {
        val = dis(gen);
    }
    return v;
}

} // namespace init
} // namespace ann
