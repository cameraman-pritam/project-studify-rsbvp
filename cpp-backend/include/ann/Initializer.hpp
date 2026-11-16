#pragma once

#include "Types.hpp"

namespace ann {
namespace init {

mtrx initMatrix(size_t rows, size_t cols, InitMethod method = InitMethod::He, unsigned int seed = 42);
vctr initVector(size_t size, float value = zero);
vctr initVectorRandom(size_t size, float minVal = -0.01F, float maxVal = 0.01F, unsigned int seed = 42);

} // namespace init
} // namespace ann
