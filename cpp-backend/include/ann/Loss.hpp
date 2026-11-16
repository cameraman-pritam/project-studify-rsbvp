#pragma once

#include "Types.hpp"

namespace ann {
namespace loss {

float computeLoss(const vctr& pred, const vctr& target, LossType type = LossType::MSE);
vctr lossGradient(const vctr& pred, const vctr& target, LossType type = LossType::MSE);

} // namespace loss
} // namespace ann
