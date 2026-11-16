#include "ann/Loss.hpp"
#include <cmath>
#include <stdexcept>
#include <algorithm>

namespace ann {
namespace loss {

float computeLoss(const vctr& pred, const vctr& target, LossType type) {
    if (pred.size() != target.size()) {
        throw std::invalid_argument("Prediction and target size mismatch in computeLoss");
    }

    size_t n = pred.size();
    float total = zero;

    if (type == LossType::MSE) {
        for (size_t i = 0; i < n; ++i) {
            float diff = pred[i] - target[i];
            total += diff * diff;
        }
        return total / static_cast<float>(n);
    } else {
        // Cross Entropy with numerical epsilon
        const float eps = 1e-7F;
        for (size_t i = 0; i < n; ++i) {
            float p = std::clamp(pred[i], eps, 1.0F - eps);
            total -= target[i] * std::log(p);
        }
        return total;
    }
}

vctr lossGradient(const vctr& pred, const vctr& target, LossType type) {
    if (pred.size() != target.size()) {
        throw std::invalid_argument("Prediction and target size mismatch in lossGradient");
    }

    size_t n = pred.size();
    vctr grad(n, zero);

    if (type == LossType::MSE) {
        for (size_t i = 0; i < n; ++i) {
            grad[i] = (2.0F / static_cast<float>(n)) * (pred[i] - target[i]);
        }
    } else {
        const float eps = 1e-7F;
        for (size_t i = 0; i < n; ++i) {
            float p = std::clamp(pred[i], eps, 1.0F - eps);
            grad[i] = (p - target[i]) / (p * (1.0F - p) + eps);
        }
    }

    return grad;
}

} // namespace loss
} // namespace ann
