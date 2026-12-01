FROM debian:bookworm

ENV DEBIAN_FRONTEND=noninteractive

# 1. Install build tools, CMake, and Crow dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    git \
    wget \
    unzip \
    ca-certificates \
    libasio-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# 2. Install CrowCpp globally
RUN git clone --depth 1 https://github.com/CrowCpp/Crow.git /tmp/Crow && \
    cmake -S /tmp/Crow -B /tmp/Crow/build \
      -DCROW_BUILD_EXAMPLES=OFF \
      -DCROW_BUILD_TESTS=OFF && \
    cmake --install /tmp/Crow/build && \
    rm -rf /tmp/Crow

# 3. Download and extract LibTorch (CPU, cxx11 ABI)
RUN wget -q https://download.pytorch.org/libtorch/cpu/libtorch-cxx11-abi-shared-with-deps-2.6.0%2Bcpu.zip -O /tmp/libtorch.zip && \
    unzip -q /tmp/libtorch.zip -d /opt && \
    rm /tmp/libtorch.zip

# 4. Copy backend files and compile
WORKDIR /app
COPY CMakeLists.txt ./
COPY src/ ./src/

RUN cmake -B build -DCMAKE_PREFIX_PATH=/opt/libtorch && \
    cmake --build build --parallel $(nproc)

EXPOSE 18080
CMD ["./build/backend-studify"]
