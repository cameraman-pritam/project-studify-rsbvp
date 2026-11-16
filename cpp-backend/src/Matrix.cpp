#include "ann/Matrix.hpp"
#include <stdexcept>
#include <numeric>
#include <cmath>

namespace ann {
namespace math {

vctr mtrxMul(const mtrx& m, const vctr& v) {
    if (m.empty()) return {};
    size_t rows = m.size();
    size_t cols = m[0].size();
    if (cols != v.size()) {
        throw std::invalid_argument("Matrix columns must match vector dimension");
    }

    vctr result(rows, zero);
    for (size_t i = 0; i < rows; ++i) {
        float acc = zero;
        for (size_t j = 0; j < cols; ++j) {
            acc += m[i][j] * v[j];
        }
        result[i] = acc;
    }
    return result;
}

mtrx mtrxMul(const mtrx& a, const mtrx& b) {
    if (a.empty() || b.empty()) return {};
    size_t rows = a.size();
    size_t inner = a[0].size();
    size_t cols = b[0].size();
    if (inner != b.size()) {
        throw std::invalid_argument("Inner matrix dimensions must match");
    }

    mtrx res(rows, vctr(cols, zero));
    for (size_t i = 0; i < rows; ++i) {
        for (size_t k = 0; k < inner; ++k) {
            for (size_t j = 0; j < cols; ++j) {
                res[i][j] += a[i][k] * b[k][j];
            }
        }
    }
    return res;
}

mtrx transpose(const mtrx& m) {
    if (m.empty()) return {};
    size_t rows = m.size();
    size_t cols = m[0].size();
    mtrx t(cols, vctr(rows, zero));
    for (size_t i = 0; i < rows; ++i) {
        for (size_t j = 0; j < cols; ++j) {
            t[j][i] = m[i][j];
        }
    }
    return t;
}

mtrx outerProduct(const vctr& a, const vctr& b) {
    size_t rows = a.size();
    size_t cols = b.size();
    mtrx res(rows, vctr(cols, zero));
    for (size_t i = 0; i < rows; ++i) {
        for (size_t j = 0; j < cols; ++j) {
            res[i][j] = a[i] * b[j];
        }
    }
    return res;
}

vctr vctrAdd(const vctr& a, const vctr& b) {
    size_t n = a.size();
    vctr res(n);
    for (size_t i = 0; i < n; ++i) {
        res[i] = a[i] + b[i];
    }
    return res;
}

vctr vctrSub(const vctr& a, const vctr& b) {
    size_t n = a.size();
    vctr res(n);
    for (size_t i = 0; i < n; ++i) {
        res[i] = a[i] - b[i];
    }
    return res;
}

vctr vctrScale(const vctr& v, float scalar) {
    vctr res(v.size());
    for (size_t i = 0; i < v.size(); ++i) {
        res[i] = v[i] * scalar;
    }
    return res;
}

vctr elementWiseMul(const vctr& a, const vctr& b) {
    size_t n = a.size();
    vctr res(n);
    for (size_t i = 0; i < n; ++i) {
        res[i] = a[i] * b[i];
    }
    return res;
}

float dot(const vctr& a, const vctr& b) {
    float sum = zero;
    for (size_t i = 0; i < a.size(); ++i) {
        sum += a[i] * b[i];
    }
    return sum;
}

size_t argmax(const vctr& v) {
    if (v.empty()) return 0;
    size_t bestIdx = 0;
    float maxVal = v[0];
    for (size_t i = 1; i < v.size(); ++i) {
        if (v[i] > maxVal) {
            maxVal = v[i];
            bestIdx = i;
        }
    }
    return bestIdx;
}

float sum(const vctr& v) {
    return std::accumulate(v.begin(), v.end(), zero);
}

} // namespace math
} // namespace ann
