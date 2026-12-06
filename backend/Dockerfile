FROM debian:bookworm

ENV DEBIAN_FRONTEND=noninteractive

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

RUN git clone --depth 1 https://github.com/CrowCpp/Crow.git /tmp/Crow && \
    cmake -S /tmp/Crow -B /tmp/Crow/build \
      -DCROW_BUILD_EXAMPLES=OFF \
      -DCROW_BUILD_TESTS=OFF && \
    cmake --install /tmp/Crow/build && \
    rm -rf /tmp/Crow

RUN wget -q https://download.pytorch.org/libtorch/cpu/libtorch-cxx11-abi-shared-with-deps-2.6.0%2Bcpu.zip -O /tmp/libtorch.zip && \
    unzip -q /tmp/libtorch.zip -d /opt && \
    rm /tmp/libtorch.zip && \
    echo "/opt/libtorch/lib" > /etc/ld.so.conf.d/libtorch.conf && \
    ldconfig

WORKDIR /app
COPY CMakeLists.txt ./
COPY include/ ./include/
COPY src/ ./src/

RUN cmake -B build -DCMAKE_PREFIX_PATH=/opt/libtorch -DCMAKE_BUILD_TYPE=Release && \
    cmake --build build --parallel $(nproc)

EXPOSE 18080
CMD ["./build/backend-studify"]