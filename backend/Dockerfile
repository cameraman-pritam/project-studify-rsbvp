# ==============================================================================
# Stage 1: Builder (C++20, Crow, LibTorch 2.6.0 CPU, SQLite3, nlohmann_json)
# ==============================================================================
FROM debian:bookworm AS builder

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
    libsqlite3-dev \
    nlohmann-json3-dev \
    && rm -rf /var/lib/apt/lists/*

RUN git clone --depth 1 https://github.com/CrowCpp/Crow.git /tmp/Crow && \
    cmake -S /tmp/Crow -B /tmp/Crow/build \
      -DCROW_BUILD_EXAMPLES=OFF \
      -DCROW_BUILD_TESTS=OFF && \
    cmake --install /tmp/Crow/build && \
    rm -rf /tmp/Crow

RUN wget -q https://download.pytorch.org/libtorch/cpu/libtorch-cxx11-abi-shared-with-deps-2.6.0%2Bcpu.zip -O /tmp/libtorch.zip && \
    unzip -q /tmp/libtorch.zip -d /opt && \
    rm /tmp/libtorch.zip

WORKDIR /src
COPY CMakeLists.txt ./
COPY include/ ./include/
COPY src/ ./src/

RUN cmake -B build -DCMAKE_PREFIX_PATH=/opt/libtorch -DCMAKE_BUILD_TYPE=Release && \
    cmake --build build --target backend-studify studify-train --parallel "$(nproc)"

# ==============================================================================
# Stage 2: Minimal Non-Root Runtime
# ==============================================================================
FROM debian:bookworm-slim AS runtime

ENV DEBIAN_FRONTEND=noninteractive \
    STUDIFY_BIND_ADDR=0.0.0.0 \
    STUDIFY_PORT=8080 \
    STUDIFY_MODEL_PATH=/app/models/grader_model.bin \
    STUDIFY_DB_PATH=/app/data/studify.db

RUN apt-get update && apt-get install -y --no-install-recommends \
    libsqlite3-0 \
    libgomp1 \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/libtorch /opt/libtorch
RUN echo "/opt/libtorch/lib" > /etc/ld.so.conf.d/libtorch.conf && ldconfig

RUN useradd --create-home --shell /bin/bash studify
WORKDIR /app

COPY --from=builder /src/build/backend-studify /app/backend-studify
COPY --from=builder /src/build/studify-train /app/studify-train
RUN mkdir -p /app/models /app/data /app/datasets /app/syllabus && \
    chown -R studify:studify /app

USER studify

VOLUME ["/app/models", "/app/data"]
EXPOSE 8080

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -fsS http://127.0.0.1:8080/api/v1/health || exit 1

CMD ["/app/backend-studify"]
