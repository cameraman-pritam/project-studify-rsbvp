#pragma once

#include "Types.hpp"
#include <vector>

namespace ann {
namespace math {

vctr mtrxMul(const mtrx& m, const vctr& v);
mtrx mtrxMul(const mtrx& a, const mtrx& b);
mtrx transpose(const mtrx& m);
mtrx outerProduct(const vctr& a, const vctr& b);

vctr vctrAdd(const vctr& a, const vctr& b);
vctr vctrSub(const vctr& a, const vctr& b);
vctr vctrScale(const vctr& v, float scalar);
vctr elementWiseMul(const vctr& a, const vctr& b);

float dot(const vctr& a, const vctr& b);
size_t argmax(const vctr& v);
float sum(const vctr& v);

} // namespace math
} // namespace ann
