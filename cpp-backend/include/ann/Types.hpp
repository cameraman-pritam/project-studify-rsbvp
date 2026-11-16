#pragma once

#include <vector>
#include <string>
#include <cstddef>

namespace ann {

using vctr = std::vector<float>;
using mtrx = std::vector<vctr>;

constexpr float zero = 0.0F;
constexpr float one = 1.0F;

enum class ActivationType {
    Linear,
    ReLU,
    LeakyReLU,
    Sigmoid,
    Softmax
};

enum class LossType {
    MSE,
    CrossEntropy
};

enum class InitMethod {
    Uniform,
    Xavier,
    He
};

} // namespace ann
